"""Datos de envío por partes: esperar a que el cliente termine (regla del dueño 06/12).

Logichat responde cada mensaje apenas llega y no tiene ajuste de espera. Entonces:
- El bot (Bloque 41) responde a los datos parciales solo «¡Recibido! 🙌», sin decir qué falta.
- Este módulo, cuando el cliente lleva 2 minutos callado y aún falta algo (teléfono, cédula o dirección),
  le pide SOLO lo que falta, una vez por cada tanda de datos.
Nunca si ya quedó registrado el pedido, si un asesor escribió o si la IA está apagada.
"""
import re
import time

import logichat
import ventas_datos as vd

RE_PIDIO = re.compile(r"nombre completo|me faltan? tus datos|tus datos de env[ií]o|p[aá]same:?\s*$", re.I | re.M)
RE_REGISTRADO = re.compile(r"pedido qued[oó] registrad", re.I)
RE_YA_PIDE = re.compile(r"(solo )?me falta|falta(n)? (tu|el|la)|te queda as[ií]|c[oó]mo prefieres pagar|pedido qued", re.I)
ESPERA_S = 120


def _txt(m):
    return (m.get("text") or m.get("transcription") or "").strip()


def faltantes(textos):
    t = " ".join(textos)
    falta = []
    if not vd.RE_TELEFONO.search(t):
        falta.append("tu teléfono")
    if not vd.RE_CEDULA.search(t):
        falta.append("tu cédula")
    if not (vd.RE_DIRECCION.search(t) and re.search(r"\d", t)):
        falta.append("tu dirección con barrio")
    return falta


def evaluar(tel, contacto, msgs, estado, ahora=None):
    ahora = ahora or time.time()
    if not logichat.es_whatsapp(tel) or contacto.get("iaDisabled"):
        return None
    i_pide = max((i for i, m in enumerate(msgs) if not vd._cliente(m) and RE_PIDIO.search(_txt(m))), default=-1)
    if i_pide < 0:
        return None
    despues = msgs[i_pide + 1:]
    cli = [m for m in despues if vd._cliente(m) and m.get("type") not in ("system", "reaction")]
    if not cli or any(m.get("type") == "image" for m in cli):
        return None
    ult_cli = max((m.get("ts") or 0) for m in cli) / 1000
    if ult_cli <= estado.get("dp:" + tel, 0) or ahora - ult_cli < ESPERA_S or ahora - ult_cli > 6 * 3600:
        return None
    if any(RE_REGISTRADO.search(_txt(m)) for m in despues if not vd._cliente(m)):
        return None
    if any(m.get("fromMe") and m.get("sentBy") for m in despues):
        return None
    if vd._cliente(msgs[-1]):
        return None   # el bot todavía no le ha respondido: que responda él primero
    textos = [_txt(m) for m in cli]
    falta = faltantes(textos)
    hay_algo = len(falta) < 3 or any(vd.RE_NOMBRE.search(t) or vd.RE_CIUDAD.search(t) for t in textos)
    if not falta or not hay_algo:
        return None
    ult_cli_i = max(i for i, m in enumerate(msgs) if vd._cliente(m))
    if any(RE_YA_PIDE.search(_txt(m)) for m in msgs[ult_cli_i + 1:]):
        estado["dp:" + tel] = ult_cli
        return None   # el bot ya le dijo qué faltaba o ya dio los datos por completos
    estado["dp:" + tel] = ult_cli
    lista = falta[0] if len(falta) == 1 else ", ".join(falta[:-1]) + " y " + falta[-1]
    return f"¡Gracias! 🙌 Para despacharte solo me falta {lista}."
