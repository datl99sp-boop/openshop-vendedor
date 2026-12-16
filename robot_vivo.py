"""Alerta de «robot caído» (pedido del dueño 14/12/2026).

El 14/12 el robot de Logichat estuvo callado de 11:22 a 15:00 (se acabó el crédito de OpenAI) y nadie se enteró.
Cada 10 minutos este módulo revisa dos señales:
  1) Prueba directa: le pregunta algo corto a la IA de Logichat (/cliente/ai-chat). Si falla 2 veces seguidas → caída.
  2) Silencio: en los chats LEÍDOS de los últimos 40 min (nunca abre chats sin leer), cuenta los mensajes de clientes
     que no tuvieron respuesta del robot en 90 s. Si hay 3 o más sin respuesta y ninguno contestado → caída.
Si hay caída, manda la plantilla aprobada al WhatsApp del dueño (ALERTA_DUENO; si no está, a ALERTA_ASESORA),
como máximo una vez por hora, y avisa cuando el robot vuelve.
"""
import os
import re
import time

import logichat

CADA_S = 600
VENTANA_S = 40 * 60
RESPUESTA_S = 90            # la IA contesta en ~5 s; el respaldo del catálogo espera 2 min y los seguimientos 1 h
MIN_PENDIENTES = 3
REPETIR_S = 3600
PLANTILLA = "aviso_asesora"
SEGUIMIENTO = re.compile(r"^(¿Te cargó bien el catálogo|Hola de nuevo 👋|¿Seguimos con tu pedido|¿Pudiste ver los diseños|"
                         r"Tu selección sigue aquí)")


def _destino():
    for var in ("ALERTA_UNICO", "ALERTA_DUENO", "ALERTA_ASESORA"):
        n = re.sub(r"\D", "", os.environ.get(var, ""))
        if n:
            return n
    return ""


def prueba_ia():
    try:
        st, r = logichat._crudo("POST", "/cliente/ai-chat", {"messages": [{"role": "user", "content": "responde solo: ok"}]})
    except Exception:  # noqa: BLE001
        return False
    return st == 200 and isinstance(r, dict) and bool(str(r.get("reply") or "").strip())


def silencio(convs, ahora):
    """(pendientes, contestados) en chats leídos recientes, sin chats que esté llevando una asesora."""
    recientes = [c for c in convs if not c.get("unread") and (c.get("lastTs") or 0) / 1000 > ahora - VENTANA_S]
    recientes.sort(key=lambda c: c.get("lastTs") or 0, reverse=True)
    lotes = []
    for c in recientes[:20]:
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{c['from']}")
        if st == 200:
            lotes.append(msgs if isinstance(msgs, list) else (msgs.get("messages") or []))
    return contar(lotes, ahora)


def contar(lotes, ahora):
    pend = ok = 0
    for msgs in lotes:
        msgs = sorted((m for m in msgs if isinstance(m.get("ts"), (int, float))), key=lambda m: m["ts"])
        if any(m.get("fromMe") and isinstance(m.get("sentBy"), dict) and m["ts"] / 1000 > ahora - 2 * VENTANA_S
               for m in msgs):
            continue   # chat atendido por una asesora (la IA puede estar apagada a propósito)
        for i, m in enumerate(msgs):
            t = m["ts"] / 1000
            if m.get("fromMe") or m.get("type") == "system" or not (ahora - VENTANA_S < t < ahora - 4 * 60):
                continue
            contesto = any(x.get("fromMe") and not isinstance(x.get("sentBy"), dict)
                           and not SEGUIMIENTO.match(x.get("text") or "")
                           and 0 <= x["ts"] / 1000 - t <= RESPUESTA_S for x in msgs[i + 1:])
            if contesto:
                ok += 1
            elif not any(not x.get("fromMe") for x in msgs[i + 1:] if x["ts"] / 1000 - t <= RESPUESTA_S):
                pend += 1   # solo el último de una ráfaga cuenta
    return pend, ok


def _avisar(cabeza, texto, log):
    para = _destino()
    if not para:
        log("sin número para la alerta (ALERTA_DUENO)")
        return False
    params = [cabeza, "Logichat", "-", texto[:200]]
    st, res = logichat.request("POST", "/cliente/meta/templates/send",
                               {"to": para, "templateName": PLANTILLA, "language": "es",
                                "components": [{"type": "body", "parameters": [{"type": "text", "text": p} for p in params]}]})
    ok = st == 200 and isinstance(res, dict) and res.get("ok")
    log(f"alerta enviada: {texto[:60]}" if ok else f"alerta NO salió: {st}")
    return ok


def revisar(convs, estado, enviar, log=print, ahora=None):
    ahora = ahora or time.time()
    if ahora - estado.get("vivo:ult", 0) < CADA_S:
        return None
    estado["vivo:ult"] = ahora
    prueba = prueba_ia()
    estado["vivo:fallos"] = 0 if prueba else estado.get("vivo:fallos", 0) + 1
    pend, ok = silencio(convs, ahora)
    caido = estado["vivo:fallos"] >= 2 or (pend >= MIN_PENDIENTES and ok == 0)
    if not caido and estado.get("vivo:caido_desde") and ok == 0:
        caido = True   # sin respuestas del robot que lo confirmen, no se da por recuperado (evita avisos que van y vienen)
    log(f"robot {'CAÍDO' if caido else 'ok'} · prueba IA {'ok' if prueba else 'falló'} · "
        f"chats leídos: {ok} contestados, {pend} sin respuesta")
    if caido:
        if not estado.get("vivo:caido_desde"):
            estado["vivo:caido_desde"] = ahora
        if enviar and ahora - estado.get("vivo:alerta", 0) >= REPETIR_S:
            motivo = ("la IA de Logichat no responde (revisar saldo de OpenAI)" if not prueba
                      else f"{pend} clientes sin respuesta del robot en los últimos 40 min" if pend
                      else f"sigue sin contestar desde hace {int((ahora - estado['vivo:caido_desde']) / 60)} min")
            if _avisar("ROBOT CAÍDO", f"El robot de Logichat parece caído: {motivo}. Revisa platform.openai.com → Facturación.", log):
                estado["vivo:alerta"] = ahora
    elif estado.get("vivo:caido_desde"):
        mins = int((ahora - estado.pop("vivo:caido_desde")) / 60)
        if enviar and estado.pop("vivo:alerta", 0):
            _avisar("ROBOT ACTIVO", f"El robot de Logichat volvió a responder (estuvo caído ~{mins} min).", log)
    return caido
