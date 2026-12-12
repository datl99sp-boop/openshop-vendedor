"""Recupera clientes calientes dentro de la ventana de 24 h (gratis, sin plantilla).

Logichat tiene configurados seguimientos automáticos (Lead 1 h / 3 h / 20 h y Pedido 1 h / 6 h / 22 h),
pero casi no los envía (04/12: 2 de cientos). Este módulo manda ESOS MISMOS textos, leídos de la
configuración de Logichat (si el dueño los cambia allá, se usan los nuevos; si los apaga, no salen).

Reglas:
- Solo si lo último del chat es nuestro y el cliente calló (nunca chats sin leer: no se abren).
- IA encendida, sin asesor asignado, sin pedido registrado, ventana de 24 h abierta, 8 a 21 h de Colombia.
- Si el cliente ya escogió (mandó fotos o se le cotizó) se usan los textos de «Pedido»; si no, los de «Lead».
- Un mensaje por paso y nunca dos seguidos: si ya pasaron varios pasos, solo el más reciente.
- Nada si el cliente dijo que no, que ya compró o que luego escribe, o si un asesor escribió.
"""
import re
import time

import logichat
import ventas_datos as vd

ETAPAS = {"Lead", "Pedido", ""}
RE_RESUMEN = re.compile(r"pedido qued[oó] registrado|resumen de tu pedido", re.I)   # resumen = ya dio los datos (07/12)
# Cotización de verdad («Las 3 te salen en $…», «Tus 4 camisetas talla M quedan en $…», «Tu camiseta … queda en $…»),
# no la tabla de precios («cada camiseta te queda en $63.300»): la tabla sola no es «ya escogió» (revisión 07/12).
RE_COTIZADO = re.compile(r"\b(tus?|las?|los?)\s+\d+\b[^\n$]{0,50}?\b(te\s+)?(quedan?|salen?)\s+(en|por)\s*\$\s?\d|"
                         r"\btu (camiseta|pantaloneta)[^\n$]{0,40}queda en \$\s?\d", re.I)
RE_NO = re.compile(r"\b(no[\s,.!]*(gracias|me interesa|quiero|estoy interesad|necesito)|ya (compr|ped)|"
                   r"luego (te )?(escribo|aviso)|despu[eé]s (te )?(escribo|aviso)|no molest|stop|basta|"
                   r"(dejen?|dejar|parar?|paren) de (escribir|enviar|mandar)|no (me )?(escriban|escribas|manden|env[ií]en)|"
                   r"no m[aá]s mensajes|no estoy interesad)", re.I)
# Rechazo fuerte: no se le vuelve a escribir NUNCA un recordatorio, aunque haya sido hace días (revisión 07/12:
# «No, gracias» → siguieron los recordatorios → «¿Pueden dejar de escribir?»).
RE_BASTA = re.compile(r"(dejen?|dejar|parar?|paren) de (escribir|enviar|mandar)|no (me )?(escriban|escribas|manden|env[ií]en)|"
                      r"no m[aá]s mensajes|no molest|\bstop\b|\bbasta\b|bloque(ar|o)|spam", re.I)
RE_TALLA = re.compile(r"\b(talla\s*(s|m|l|xl|xxl|2xl)|xxl|2xl|xl)\b|^\s*(s|m|l)\s*$|\b(28|30|32|34|36|38)\b|"
                      r"\b(soy|uso|la|en|una|de)\s+(s|m|l)\b", re.I | re.M)
ENTRE_RECORDATORIOS_S = 12 * 3600   # nunca dos recordatorios (nuestros o de Logichat) a menos de 12 h
MAX_FETCH = 25
MAX_POR_SILENCIO = 2
_REGLAS = {"ts": 0, "v": None}


def _saliente(m):
    return bool(m.get("fromAI") or m.get("fromMe"))


def _texto(m):
    return (m.get("text") or m.get("transcription") or "").strip()


def reglas():
    """{'Lead': [(h, texto)…], 'Pedido': […]} con las reglas ACTIVAS de Logichat (cache 10 min)."""
    if _REGLAS["v"] is not None and time.time() - _REGLAS["ts"] < 600:
        return _REGLAS["v"]
    st, data = logichat.request("GET", "/cliente/data")
    out = {"Lead": [], "Pedido": []}
    for r in ((data or {}).get("followup_rules") or []) if st == 200 else []:
        if r.get("active") and r.get("stageName") in out and r.get("message") and not r.get("labelId"):
            out[r["stageName"]].append((float(r.get("hours") or 0), r["message"].strip()))
    for k in out:
        out[k].sort()
    _REGLAS.update(ts=time.time(), v=out)
    return out


def hora_colombia(ahora=None):
    return time.gmtime((ahora or time.time()) - 5 * 3600).tm_hour


def evaluar(tel, contacto, msgs, estado, ahora=None, pasos=None):
    """Devuelve (texto, clave) a enviar, o None. Deja en estado['segnext:'+tel] cuándo volver a mirar."""
    ahora = ahora or time.time()
    pasos = pasos if pasos is not None else reglas()
    # 11/12: con el reparto Yasly/Ximena TODO chat nuevo tiene asesora asignada; eso ya no significa que una
    # persona lo atiende. La señal real es la IA apagada o que la asesora escribió (sentBy, más abajo).
    if not logichat.es_whatsapp(tel) or contacto.get("iaDisabled"):
        return None
    msgs = [m for m in msgs if m.get("type") not in ("system", "reaction") and not re.match(r"asignado a:", _texto(m), re.I)]
    i_cli = max((i for i, m in enumerate(msgs) if not _saliente(m)), default=-1)
    if i_cli < 0:
        return None
    lc = (msgs[i_cli].get("ts") or 0) / 1000
    despues = msgs[i_cli + 1:]
    if not despues:
        return None   # le toca responder al bot, no a un seguimiento
    if any(m.get("fromMe") and m.get("sentBy") for m in despues):
        return None   # un asesor tiene la conversación
    if any(RE_RESUMEN.search(_texto(m)) for m in msgs if _saliente(m)):
        return None   # ya compró: eso lo maneja la venta adicional
    cli_txt = [_texto(m) for m in msgs if not _saliente(m)]
    # La última tanda del cliente (todo lo que escribió desde nuestro mensaje anterior).
    i_prev = max((i for i, m in enumerate(msgs[:i_cli]) if _saliente(m)), default=-1)
    tanda = " ".join(_texto(m) for m in msgs[i_prev + 1:i_cli + 1] if not _saliente(m))
    if any(RE_BASTA.search(t) for t in cli_txt) or RE_NO.search(tanda):
        estado["segnext:" + tel] = ahora + 365 * 86400
        estado["segno:" + tel] = lc   # ronda() lo pasa a «Perdido» para que Logichat tampoco le escriba
        return None
    if vd.datos_completos(msgs, ahora)[0]:
        return None   # ya mandó sus datos: eso es del asesor, no de un recordatorio (revisión 07/12)
    # «Pedido» (los textos que piden datos) SOLO si se le dio un total de verdad; fotos sin total = «Lead».
    escogio = any(_saliente(m) and RE_COTIZADO.search(_texto(m)) for m in msgs)
    lista = pasos.get("Pedido" if escogio else "Lead") or []
    horas = (ahora - lc) / 3600
    if horas >= 23.5 or not lista:
        estado["segnext:" + tel] = ahora + 365 * 86400
        return None
    hechos = estado.get("seg:" + tel) or {}
    if hechos.get("lc") != lc:
        hechos = {"lc": lc, "h": -1, "n": 0}
    if hechos.get("n", 0) >= MAX_POR_SILENCIO:
        estado["segnext:" + tel] = ahora + 365 * 86400
        return None   # tope del dueño (07/12): máximo 2 recordatorios mientras el cliente no conteste
    vencidos = [(h, t) for h, t in lista if h <= horas and h > hechos["h"]]
    futuros = [h for h, _ in lista if h > horas]
    estado["segnext:" + tel] = lc + (futuros[0] * 3600 if futuros else 24 * 3600)
    if not vencidos:
        return None
    h, texto = vencidos[-1]
    if re.search(r"qu[eé] talla", texto, re.I) and RE_TALLA.search(" ".join(_texto(m) for m in msgs if not _saliente(m))):
        estado["seg:" + tel] = {"lc": lc, "h": h, "n": hechos.get("n", 0)}
        return None   # ese paso le pregunta la talla y ya la dijo
    if re.search(r"cat[aá]logo", texto, re.I) and not any("drive.google.com" in _texto(m) for m in msgs if _saliente(m)):
        estado["seg:" + tel] = {"lc": lc, "h": h, "n": hechos.get("n", 0)}
        return None   # (11/12) no preguntar «¿te cargó el catálogo?» si nunca se le mandó
    ult = max((m.get("ts") or 0) for m in despues) / 1000
    if ahora - ult < 45 * 60:
        estado["segnext:" + tel] = ult + 45 * 60
        return None   # le acabamos de escribir
    if not (8 <= hora_colombia(ahora) < 21):
        estado["segnext:" + tel] = ahora + 1800
        return None
    if any(texto[:30] in _texto(m) for m in despues):
        estado["seg:" + tel] = {"lc": lc, "h": h, "n": hechos.get("n", 0) + 1}   # Logichat ya lo mandó
        return None
    previos = {t[:25] for v in pasos.values() for _, t in v}
    ult_rec = max(((m.get("ts") or 0) / 1000 for m in despues if _texto(m)[:25] in previos), default=0)
    if ahora - ult_rec < ENTRE_RECORDATORIOS_S:
        estado["segnext:" + tel] = ult_rec + ENTRE_RECORDATORIOS_S
        return None   # ya le llegó un recordatorio hace menos de 12 h
    return texto, {"lc": lc, "h": h, "n": hechos.get("n", 0) + 1}


def ronda(convs, crm, estado, enviar, log=print, enviar_fn=None):
    """Revisa los chats en ventana con el cliente callado. Devuelve cuántos seguimientos salieron."""
    ahora = time.time()
    pasos = reglas()
    cand = []
    for c in convs:
        tel = c.get("from") or ""
        if not tel or c.get("unread") or c.get("closed") or c.get("lastFromClient"):
            continue
        if (c.get("stageName") or "") not in ETAPAS:
            continue
        if ahora - (c.get("lastTs") or 0) / 1000 > 23.5 * 3600:
            continue
        if estado.get("segnext:" + tel, 0) > ahora and estado.get("segts:" + tel) == c.get("lastTs"):
            continue
        cand.append(c)
    cand.sort(key=lambda c: -(c.get("lastTs") or 0))   # primero los más recientes: el de 1 h no puede esperar
    enviados = 0
    for c in cand[:MAX_FETCH]:
        tel = c["from"]
        if estado.get("segno:" + tel) and not estado.get("segperdido:" + tel) and enviar:
            perdido(tel, {**c, **crm.get(tel, {})}, estado, log)
        tel = c["from"]
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
        if isinstance(msgs, dict):
            msgs = msgs.get("messages") or []
        if st != 200 or not isinstance(msgs, list):
            continue
        estado["segts:" + tel] = c.get("lastTs")
        r = evaluar(tel, {**c, **crm.get(tel, {})}, msgs, estado, ahora, pasos)
        if estado.get("segno:" + tel) and not estado.get("segperdido:" + tel) and enviar:
            perdido(tel, {**c, **crm.get(tel, {})}, estado, log)
        if not r:
            continue
        texto, marca = r
        if enviar:
            ok, _ = enviar_fn(tel, texto, {**c, **crm.get(tel, {})})
            if ok:
                estado["seg:" + tel] = marca
                enviados += 1
            log(f"seguimiento {marca['h']:g} h" + ("" if ok else " (no se pudo enviar)"))
        else:
            log(f"(prueba) seguimiento {marca['h']:g} h: {texto[:60]}…")
    return enviados


_ETAPA_PERDIDO = {}


def perdido(tel, contacto, estado, log=print):
    """El cliente dijo que no / que dejen de escribir: pasa el chat a «Perdido» para que los seguimientos
    automáticos de Logichat (van por etapa Lead/Pedido) tampoco le escriban. La IA sigue encendida:
    si él vuelve a escribir, el bot le contesta normal. Solo desde Lead/Pedido/sin etapa."""
    estado["segperdido:" + tel] = time.time()
    if (contacto.get("stageName") or "") not in ETAPAS:
        return False
    if "v" not in _ETAPA_PERDIDO:
        st, etapas = logichat.request("GET", "/api/stages")
        _ETAPA_PERDIDO["v"] = next((e for e in (etapas or []) if e.get("name") == "Perdido"), None) if st == 200 else None
    e = _ETAPA_PERDIDO["v"]
    if not e:
        return False
    nota = time.strftime("%d/%m %H:%M", time.gmtime(time.time() - 5 * 3600)) + \
        " 🔕 Pidió no recibir más mensajes: sin recordatorios (pasado a Perdido)."
    campos = {"stageId": e["id"], "stageName": e["name"], "updatedAt": int(time.time() * 1000),
              "notes": (nota + "\n\n" + (contacto.get("notes") or "")).strip()}
    st, _ = logichat.request("PATCH", f"/api/contacts/{tel}", campos)
    log("recordatorios apagados: el cliente dijo que no" + ("" if st == 200 else f" (no se pudo mover: {st})"))
    return st == 200
