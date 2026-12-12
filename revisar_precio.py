"""Revisa el precio de los pedidos que registra el bot (pedido del dueño 12/12: camisetas y pantalonetas
tienen precios distintos y el bot a veces se equivoca). Si no cuadra con la tabla, deja una nota en el chat
y la etiqueta «Por revisar» para que la asesora corrija ANTES de despachar. No le escribe al cliente."""
import re
import time

import logichat

CAM = {1: 99900, 2: 149900, 3: 189900, 4: 229900, 5: 269900, 6: 309900}
PAN = {1: 89900, 2: 129900, 3: 159900, 4: 199900, 5: 239900, 6: 279900}
RE_REGISTRO = re.compile(r"qued[oó] registrad|resumen de tu pedido", re.I)
RE_LINEA = re.compile(r"(\d+)\s+(camisetas?|pantalonetas?)([^\n$]{0,60}?)\$\s?([\d.]{5,9})", re.I)
N = {"una": 1}


def esperado(texto):
    """(cantidad, producto, dicho, correcto) si es un pedido de UN producto (1-6 prendas) con precio que no cuadra."""
    lineas = RE_LINEA.findall(texto)
    prods = {p.lower()[:3] for _, p, _, _ in lineas}
    if len(lineas) != 1 or len(prods) != 1 or re.search(r"\d", lineas[0][2]):
        return None   # mezclas y varios renglones: los revisa la asesora con los Bloques 19/20
    n, prod, val = int(lineas[0][0]), lineas[0][1].lower(), int(lineas[0][3].replace(".", ""))
    tabla = CAM if prod.startswith("cam") else PAN
    if n not in tabla:
        return None
    bien = tabla[n]
    validos = {bien}
    if re.search(r"transfer", texto, re.I) and not re.search(r"al recibir|contra ?entrega", texto, re.I):
        validos.add(round(bien * 0.95))
        validos.add(round(bien * 0.95) // 5 * 5)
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
        r = esperado(t)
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
