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

ETAPAS = {"Lead", "Pedido", ""}
RE_RESUMEN = re.compile(r"pedido qued[oó] registrado", re.I)
# Cotización de verdad («Las 3 te salen en $…», «Tus 4 camisetas talla M quedan en $…», «Tu camiseta … queda en $…»),
# no la tabla de precios («cada camiseta te queda en $63.300»): la tabla sola no es «ya escogió» (revisión 07/12).
RE_COTIZADO = re.compile(r"\b(tus?|las?|los?)\s+\d+\b[^\n$]{0,50}?\b(te\s+)?(quedan?|salen?)\s+(en|por)\s*\$\s?\d|"
                         r"\btu (camiseta|pantaloneta)[^\n$]{0,40}queda en \$\s?\d", re.I)
RE_NO = re.compile(r"\b(no (gracias|me interesa|quiero|estoy interesad)|ya (compr|ped)|luego (te )?(escribo|aviso)|"
                   r"despu[eé]s (te )?(escribo|aviso)|no molest|stop|basta)\b", re.I)
RE_TALLA = re.compile(r"\b(talla\s*(s|m|l|xl|xxl|2xl)|xxl|2xl|xl)\b|^\s*(s|m|l)\s*$|\b(28|30|32|34|36|38)\b", re.I | re.M)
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
    if not logichat.es_whatsapp(tel) or contacto.get("iaDisabled") or contacto.get("advisorId"):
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
    if RE_NO.search(" ".join(_texto(m) for m in msgs[max(0, i_cli - 1):i_cli + 1] if not _saliente(m))):
        return None
    escogio = any(m.get("type") == "image" and not _saliente(m) for m in msgs) or \
        any(_saliente(m) and RE_COTIZADO.search(_texto(m)) for m in msgs)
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
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
        if isinstance(msgs, dict):
            msgs = msgs.get("messages") or []
        if st != 200 or not isinstance(msgs, list):
            continue
        estado["segts:" + tel] = c.get("lastTs")
        r = evaluar(tel, {**c, **crm.get(tel, {})}, msgs, estado, ahora, pasos)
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
