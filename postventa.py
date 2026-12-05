"""Venta adicional DESPUÉS de comprar (regla del dueño 04/12: «solo después de comprar»).

Cuando el pedido quedó registrado («Tu pedido quedó registrado: 🛍️ 3 pantalonetas…»), una sola vez se le
ofrece al cliente UNA prenda de la otra colección al precio por unidad del paquete que completa (tabla de
promos: 3 pantalonetas → camiseta a $57.475; 1 camiseta → pantaloneta a $64.950), ofreciéndole el catálogo
y preguntando su talla (nunca «¿te la agrego?» sin que haya visto diseños).

Solo se manda si: pasaron 3 min desde el resumen (y menos de 6 h), el cliente no está preguntando otra cosa,
ningún asesor escribió después y el pedido es de una sola colección con menos de 6 prendas.
"""
import re
import time

import logichat
import promos

RE_RESUMEN = re.compile(r"pedido qued[oó] registrado", re.I)
RE_LINEA = re.compile(r"(\d+)\s+(camisetas?|pantalonetas?)\b", re.I)
RE_CORTO_OK = re.compile(r"^\W*(ok|okay|listo|gracias|muchas gracias|perfecto|vale|bueno|dale|super|súper|"
                         r"genial|de una|sí|si|ok gracias|listo gracias|bendiciones|👍|🙏|❤️)\W*$", re.I)
SINGULAR = {"camisetas": "camiseta", "pantalonetas": "pantaloneta"}


def _saliente(m):
    return bool(m.get("fromAI") or m.get("fromMe"))


def _texto(m):
    return (m.get("text") or m.get("transcription") or "").strip()


def _relevante(m):
    """Fuera los avisos del sistema («Asignado a: …»), reacciones y stickers/fotos sin texto del cliente."""
    if m.get("type") in ("system", "reaction") or re.match(r"asignado a:", _texto(m), re.I):
        return False
    return _saliente(m) or bool(_texto(m))


def pedido_del_resumen(texto):
    """{'camisetas': n, 'pantalonetas': m} a partir de las líneas 🛍️ del resumen."""
    cuenta = {}
    for linea in texto.splitlines():
        if "🛍" not in linea and "$" not in linea:
            continue
        for n, prod in RE_LINEA.findall(linea):
            clave = prod.lower() if prod.lower().endswith("s") else prod.lower() + "s"
            cuenta[clave] = cuenta.get(clave, 0) + int(n)
    return cuenta


def evaluar(tel, contacto, msgs, estado, ahora=None):
    """Devuelve el mensaje a enviar, o None. Marca estado['upv:'+tel] con el ts del resumen ya atendido."""
    ahora = ahora or time.time()
    if not logichat.es_whatsapp(tel) or contacto.get("iaDisabled"):
        return None
    i_res = max((i for i, m in enumerate(msgs) if _saliente(m) and RE_RESUMEN.search(m.get("text") or "")),
                default=-1)
    if i_res < 0:
        return None
    res = msgs[i_res]
    ts = res.get("ts") or 0
    if ts <= estado.get("upv:" + tel, 0):
        return None
    edad = ahora - ts / 1000
    if edad < 180 or edad > 6 * 3600:
        return None
    despues = [m for m in msgs[i_res + 1:] if _relevante(m)]
    # Un asesor tomó el chat: no interrumpir.
    if any(m.get("fromMe") and m.get("sentBy") for m in despues):
        estado["upv:" + tel] = ts
        return None
    # Esperar a que la conversación quede tranquila: el último mensaje tiene 3 min o más y, si es del
    # cliente, es solo un «gracias/ok» (si preguntó algo, primero se le responde).
    ultimo = despues[-1] if despues else res
    if ahora - (ultimo.get("ts") or 0) / 1000 < 180:
        return None
    if not _saliente(ultimo) and not RE_CORTO_OK.match(_texto(ultimo)):
        return None
    # Si lo último fue una pregunta nuestra (ej. «¿cómo prefieres pagar?»), darle 30 min para responder.
    if _saliente(ultimo) and "?" in _texto(ultimo)[-250:] and ahora - (ultimo.get("ts") or 0) / 1000 < 1800:
        return None
    if any(_saliente(m) and re.search(r"puedes sumar|sumarle una|oportunidad de sumar", _texto(m), re.I) for m in despues):
        estado["upv:" + tel] = ts
        return None   # el bot ya le ofreció sumar algo después del pedido
    if any(_saliente(m) and re.search(r"puedes sumar|sumarle una", m.get("text") or "", re.I)
           and ts - (m.get("ts") or 0) < 30 * 60 * 1000 for m in msgs[:i_res]):
        estado["upv:" + tel] = ts
        return None   # se la acabamos de ofrecer en la cotización
    pedido = pedido_del_resumen(res.get("text") or "")
    estado["upv:" + tel] = ts
    if len(pedido) != 1:
        return None   # mezclado o sin detalle: lo ve el asesor
    producto, n = next(iter(pedido.items()))
    oferta = promos.oferta_cruzada(producto, n)
    if not oferta or n < 1:
        return None
    otro, valor = oferta
    if any(not _saliente(m) and re.search(otro[:-2], _texto(m), re.I) for m in despues):
        return None   # ya está pidiendo esa colección
    return (f"🎁 Ya que tu pedido quedó listo, puedes sumarle una {SINGULAR[otro]} por solo "
            f"{promos.pesos(valor)}, también con envío gratis. ¿Te comparto el catálogo de {otro}? Dime tu talla 😉")
