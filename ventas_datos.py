"""Venta por datos completos (regla del dueño).

«La gente no manda datos privados porque sí: los manda porque ya quiere que le envíen.»
Cuando el cliente manda sus datos de envío completos, el chat es una VENTA aunque el asesor no lo
haya movido: se pasa a «GestionarPedido» (la etapa de venta por gestionar), con el valor del pedido,
el asesor de pedidos y una nota. Desde ahí se cuenta como venta y se reporta a Meta.

Datos completos = dirección (con número) + teléfono o cédula, escritos por el cliente en los últimos 3 días;
o un solo mensaje con al menos 3 datos (nombre, cédula, teléfono, dirección, ciudad).
"""
import os
import re
import time

import logichat

ETAPA_VENTA = "GestionarPedido"
# Solo se mueven chats que están antes de la venta. Las etapas de personas no se tocan.
ETAPAS_ANTES = {"", "Conversaciones", "Lead", "Pedido", "Perdido"}
VENTANA_S = 2 * 24 * 3600
ASESOR = os.environ.get("VENDEDOR_ASESOR", "Fabian")

RE_DIRECCION = re.compile(r"\b(calle|cll|cl|carrera|cra|kr|kra|diagonal|dg|transversal|tv|avenida|av|"
                          r"barrio|apto|apartamento|manzana|mz|torre|vereda|conjunto|casa|bloque|sector|"
                          r"urbanizaci[oó]n|urb)\b|#\s*\d|\bn[°ºo]\.?\s*\d", re.I)
RE_TELEFONO = re.compile(r"\b3\d{2}[\s.-]?\d{3}[\s.-]?\d{4}\b")
RE_CEDULA = re.compile(r"\b(c\.?\s?c\.?|c[eé]dula|documento|identificaci[oó]n)\s*[:#.]?\s*[\d.\s]{6,15}"
                       r"|\b\d{1,3}\.\d{3}\.\d{3}\b|\b1\d{9}\b|\b\d{7,8}\b", re.I)
RE_NOMBRE = re.compile(r"\bnombre\s*(completo)?\s*[:\-]|\bme llamo\b|\bsoy [A-ZÁÉÍÓÚ][a-záéíóú]+ [A-ZÁÉÍÓÚ]", re.I)
RE_CIUDAD = re.compile(r"\b(ciudad|municipio|departamento)\s*[:\-]|\b(bogot[aá]|medell[ií]n|cali|barranquilla|"
                       r"cartagena|bucaramanga|c[uú]cuta|pereira|manizales|ibagu[eé]|villavicencio|santa marta|"
                       r"neiva|pasto|monter[ií]a|valledupar|armenia|sincelejo|popay[aá]n|tunja|floridablanca|"
                       r"gir[oó]n|piedecuesta|soacha|bello|envigado|itag[uü][ií]|soledad|palmira|yopal|riohacha)\b", re.I)
RE_SI = re.compile(r"^(s[ií]+|si se[ñn]or|sr|correcto|exacto|as[ií] es|claro|dale|ok|listo|esos|los mismos|a esos)\b", re.I)
RE_PRECIO = re.compile(r"\$\s?(\d{2,3}(?:[.,]\d{3})+)")


def _txt(m):
    return m.get("text") or m.get("transcription") or ""


def _cliente(m):
    return not (m.get("fromAI") or m.get("fromMe"))


def datos_completos(msgs, ahora=None):
    """Devuelve (True, ts_del_dato) si el cliente ya mandó sus datos de envío; si no, (False, 0)."""
    ahora = ahora or time.time()
    recientes = [m for m in msgs if _cliente(m) and ahora - (m.get("ts") or 0) / 1000 < VENTANA_S]
    if not recientes:
        return False, 0
    for m in recientes:   # un solo mensaje con los datos juntos
        t = _txt(m)
        n = sum(bool(r.search(t)) for r in (RE_NOMBRE, RE_CEDULA, RE_TELEFONO, RE_CIUDAD)) + \
            bool(RE_DIRECCION.search(t) and re.search(r"\d", t))
        if n >= 3:
            return True, m.get("ts") or 0
    # El asesor/bot repite los datos («A esos mismos datos?») y el cliente confirma «sí».
    for i, m in enumerate(msgs):
        if _cliente(m) or ahora - (m.get("ts") or 0) / 1000 > VENTANA_S:
            continue
        t = _txt(m)
        tiene_dir = bool(RE_DIRECCION.search(t) and re.search(r"\d", t)) or bool(
            RE_CIUDAD.search(t) or RE_NOMBRE.search(t) or re.search(r"direcci[oó]n|esos (mismos )?datos", t, re.I))
        if not (tiene_dir and (RE_TELEFONO.search(t) or RE_CEDULA.search(t))) or RE_PRECIO.search(t):
            continue
        resp = next((x for x in msgs[i + 1:i + 6] if _cliente(x)), None)
        if resp and RE_SI.match(_txt(resp).strip()):
            return True, resp.get("ts") or 0
    con_dir = [m for m in recientes if RE_DIRECCION.search(_txt(m)) and re.search(r"\d", _txt(m))]
    todo = " ".join(_txt(m) for m in recientes)
    if con_dir and (RE_TELEFONO.search(todo) or RE_CEDULA.search(todo)):
        return True, max(m.get("ts") or 0 for m in recientes if m in con_dir or RE_TELEFONO.search(_txt(m))
                         or RE_CEDULA.search(_txt(m)))
    return False, 0


def valor_pedido(msgs, contacto):
    """El valor del CRM; si no hay, el último total que le escribimos al cliente."""
    if contacto.get("dealValue"):
        return contacto["dealValue"]
    for m in reversed(msgs):
        if not _cliente(m):
            p = RE_PRECIO.search(_txt(m))
            if p:
                v = int(re.sub(r"\D", "", p.group(1)))
                if 40_000 <= v <= 5_000_000:
                    return v
    return 0


_CACHE = {}


def _etapa_y_asesor():
    if not _CACHE:
        _, etapas = logichat.request("GET", "/api/stages")
        _, asesores = logichat.request("GET", "/api/advisors")
        _CACHE["etapa"] = next((e for e in (etapas or []) if e.get("name") == ETAPA_VENTA), None)
        _CACHE["asesor"] = next((a for a in (asesores if isinstance(asesores, list) else [])
                                 if (a.get("name") or "").lower() == ASESOR.lower()), None)
    return _CACHE["etapa"], _CACHE["asesor"]


def revisar(tel, contacto, msgs, enviar=True):
    """Si el chat tiene datos completos y está antes de la venta, lo mueve a venta. Devuelve el valor o None."""
    if (contacto.get("stageName") or "") not in ETAPAS_ANTES:
        return None
    ok, ts = datos_completos(msgs)
    if not ok:
        return None
    valor = valor_pedido(msgs, contacto)
    if not enviar:
        return valor
    etapa, asesor = _etapa_y_asesor()
    if not etapa:
        return None
    campos = {"stageId": etapa["id"], "stageName": etapa["name"], "updatedAt": int(time.time() * 1000)}
    if valor and not contacto.get("dealValue"):
        campos["dealValue"] = valor
    if asesor and not contacto.get("advisorId"):
        campos.update(advisorId=asesor["id"], advisorName=asesor["name"])
    nota = (f"💰 VENTA (datos completos) {time.strftime('%d/%m %H:%M', time.localtime(ts / 1000))}: "
            f"el cliente mandó sus datos de envío. Validar disponibilidad y despachar.")
    campos["notes"] = (nota + "\n\n" + (contacto.get("notes") or "")).strip()
    st, _ = logichat.request("PATCH", f"/api/contacts/{tel}", campos)
    if st == 200:
        contacto.update(stageName=etapa["name"], stageId=etapa["id"])
        return valor
    return None
