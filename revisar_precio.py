"""Revisa el precio de los pedidos que registra el bot (pedido del dueño 12/12: camisetas y pantalonetas
tienen precios distintos y el bot a veces se equivoca). Si no cuadra con la tabla, deja una nota en el chat
y la etiqueta «Por revisar» para que la asesora corrija ANTES de despachar. No le escribe al cliente."""
import re
import time

import logichat

from precios_fijos import CAMISETAS as CAM, PANTALONETAS as PAN   # precios blindados del dueño
from precios_fijos import PANTALONETAS_ANTERIOR as PAN_ANT, CAMBIO_PANTALONETAS_MS as CAMBIO


def precio_anterior(msgs):
    """¿En este chat ya se cotizó pantalonetas con el precio anterior antes del cambio? (se le respeta)"""
    viejos = {f"{v:,}".replace(",", ".") for v in PAN_ANT.values()}
    for m in msgs:
        if (m.get("ts") or 0) >= CAMBIO or not m.get("fromMe"):
            continue
        t = m.get("text") or ""
        if re.search(r"pantalonet", t, re.I) and any("$" + v in t.replace("$ ", "$") for v in viejos):
            return True
    return False
RE_REGISTRO = re.compile(r"qued[oó] registrad|resumen de tu pedido", re.I)
RE_LINEA = re.compile(r"(\d+)\s+(camisetas?|pantalonetas?)([^\n$]{0,60}?)\$\s?([\d.]{5,9})", re.I)
N = {"una": 1}


def esperado(texto, anterior=False):
    """(cantidad, producto, dicho, correcto) si es un pedido de UN producto (1-6 prendas) con precio que no cuadra."""
    if RE_ZONA_LEJANA.search(texto):
        return None   # total con aporte al flete de zona lejana
    lineas = RE_LINEA.findall(texto)
    prods = {p.lower()[:3] for _, p, _, _ in lineas}
    if len(lineas) != 1 or len(prods) != 1 or re.search(r"\d", lineas[0][2]):
        return None   # mezclas y varios renglones: los revisa la asesora con los Bloques 19/20
    n, prod, val = int(lineas[0][0]), lineas[0][1].lower(), int(lineas[0][3].replace(".", ""))
    tabla = CAM if prod.startswith("cam") else PAN
    if n not in tabla:
        return None
    bien = tabla[n]
    validos = {bien} | ({PAN_ANT[n]} if anterior and tabla is PAN else set())
    if re.search(r"transfer", texto, re.I) and not re.search(r"al recibir|contra ?entrega", texto, re.I):
        validos.add(round(bien * 0.95))
        validos.add(round(bien * 0.95) // 5 * 5)
    if re.search(r"transfer", texto, re.I) and not re.search(r"al recibir|contra ?entrega", texto, re.I):
        validos |= {round(v * 0.95) for v in list(validos)} | {round(v * 0.95) // 5 * 5 for v in list(validos)}
    if any(abs(val - v) <= 5 for v in validos):
        return None
    return n, prod, val, bien


def revisar(tel, contacto, msgs, estado, aplicar=True):
    """Devuelve el texto de la nota si encontró un precio malo en un pedido registrado (una vez por mensaje)."""
    if not estado.get("precio:limpio") or time.time() - estado["precio:limpio"] > 86400:
        for k in [k for k in estado if k.startswith("precio:") and k != "precio:limpio"
                  and time.time() - estado[k] > 3 * 86400]:
            del estado[k]
        estado["precio:limpio"] = time.time()
    for m in msgs[-15:]:
        if not m.get("fromAI"):
            continue
        t = m.get("text") or ""
        if not RE_REGISTRO.search(t):
            continue
        clave = f"precio:{tel}:{m.get('ts')}"
        if estado.get(clave):
            continue
        estado[clave] = time.time()
        r = esperado(t, precio_anterior(msgs))
        if not r:
            continue
        n, prod, val, bien = r
        nota = (f"⚠️ REVISAR PRECIO ({time.strftime('%d/%m %H:%M')}): el bot registró {n} {prod} en ${val:,}"
                f" y la tabla dice ${bien:,}. Corregir con el cliente antes de despachar.").replace(",", ".")
        if aplicar:
            campos = {"notes": (nota + "\n\n" + (contacto.get("notes") or "")).strip(),
                      "updatedAt": int(time.time() * 1000)}
            logichat.request("PATCH", f"/api/contacts/{tel}", campos)
            contacto["notes"] = campos["notes"]
            try:
                import revision
                revision.poner(tel, contacto, [revision.POR_REVISAR], True)
            except Exception:  # noqa: BLE001
                pass
        return nota
    return None


# ── Corrección en vivo (pedido del dueño 12/12: «no equivocarse en precios») ────────────────────────────
RE_NO_CORREGIR = re.compile(r"transfer|mayor|c/u|cada una|docena|descuento|5 ?%|nequi|anticipad", re.I)
# 17/12 (dueño): zonas lejanas suman aporte al flete; esos totales no se corrigen (los revisa la asesora)
RE_ZONA_LEJANA = re.compile(r"flete|aporte|san andr[eé]s|providencia|mit[uú]|vaup[eé]s|leticia|amazonas|"
                            r"in[ií]rida|guain[ií]a|bah[ií]a solano", re.I)
RE_CANT = re.compile(r"(\d+)\s+(camisetas?|pantalonetas?)([^\n$]{0,50}?)\$\s?([\d.]{5,9})", re.I)


def correccion(texto, anterior=False):
    """Si un mensaje del bot dice «N camisetas/pantalonetas … $X» con un X que no es el de la tabla, el texto
    corregido; si no, None. Solo casos claros: un producto, 1-6 prendas, sin transferencia/mayor/mezcla."""
    if RE_NO_CORREGIR.search(texto) or RE_ZONA_LEJANA.search(texto):
        return None
    if re.search(r"camiset", texto, re.I) and re.search(r"pantalonet", texto, re.I):
        return None
    hallados = RE_CANT.findall(texto)
    if len({(n, p.lower()[:3]) for n, p, _, _ in hallados}) != 1 or re.search(r"\d", hallados[0][2]):
        return None
    n, prod, _, val = hallados[0]
    n, val = int(n), int(val.replace(".", ""))
    tabla = CAM if prod.lower().startswith("cam") else PAN
    if n not in tabla or abs(tabla[n] - val) <= 5:
        return None
    if anterior and tabla is PAN and abs(PAN_ANT[n] - val) <= 5:
        return None   # cliente que ya venía con el precio anterior: se le respeta
    nombre = ("camiseta" if n == 1 else "camisetas") if tabla is CAM else ("pantaloneta" if n == 1 else "pantalonetas")
    precio = f"{tabla[n]:,}".replace(",", ".")
    verbo = "te queda" if n == 1 else "te quedan"
    return f"Te corrijo 🙏 {n} {nombre} {verbo} en ${precio}, con envío gratis y pagas al recibir."


def corregir(tel, contacto, msgs, estado, ahora=None):
    """Texto de corrección para el último mensaje del bot (máx. 15 min), una vez por mensaje."""
    ahora = ahora or time.time()
    if contacto.get("iaDisabled"):
        return None
    for m in reversed(msgs[-8:]):
        if not m.get("fromAI"):
            continue
        if ahora - (m.get("ts") or 0) / 1000 > 900:
            return None
        clave = f"precio:c:{tel}:{m.get('ts')}"
        if estado.get(clave):
            return None
        estado[clave] = ahora
        return correccion(m.get("text") or "", precio_anterior(msgs))
    return None
