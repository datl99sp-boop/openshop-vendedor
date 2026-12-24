"""Revisa el precio de los pedidos que registra el bot (pedido del dueño 12/12: camisetas y pantalonetas
tienen precios distintos y el bot a veces se equivoca). Si no cuadra con la tabla, deja una nota en el chat
y la etiqueta «Por revisar» para que la asesora corrija ANTES de despachar. No le escribe al cliente."""
import re
import time

import logichat

from precios_fijos import CAMISETAS as CAM, PANTALONETAS as PAN   # precios blindados del dueño
from precios_fijos import PANTALONETAS_ANTERIOR as PAN_ANT, CAMBIO_PANTALONETAS_MS as CAMBIO
from precios_fijos import CAMISETAS_ANTERIOR as CAM_ANT, CAMBIO_CAMISETAS_MS as CAMBIO_CAM


def precio_anterior(msgs):
    """Productos que en este chat ya se cotizaron con el precio anterior antes de su cambio (se les respeta):
    conjunto con "pan" y/o "cam"."""
    def fmt(v):
        return "$" + f"{v:,}".replace(",", ".")
    reglas = (("pan", r"pantalonet", PAN_ANT, CAMBIO, set()),
              ("cam", r"camiset", CAM_ANT, CAMBIO_CAM, {PAN[1]}))   # $99.900 también es 1 pantaloneta hoy
    sal = set()
    for m in msgs:
        if not m.get("fromMe"):
            continue
        t = (m.get("text") or "").replace("$ ", "$")
        for clave, patron, ant, corte, ambiguos in reglas:
            if clave in sal or (m.get("ts") or 0) >= corte or not re.search(patron, t, re.I):
                continue
            otra = re.search(r"pantalonet" if clave == "cam" else r"camiset", t, re.I)
            if any(fmt(v) in t for v in ant.values() if not (otra and v in ambiguos)):
                sal.add(clave)
    return sal


def _tiene(anterior, clave):
    """anterior: conjunto de productos con precio anterior (o True/False por compatibilidad = pantalonetas)."""
    if isinstance(anterior, (set, frozenset, list, tuple)):
        return clave in anterior
    return bool(anterior) and clave == "pan"


RE_REGISTRO = re.compile(r"qued[oó] registrad|resumen de tu pedido", re.I)
RE_LINEA = re.compile(r"(\d+)\s+(camisetas?|pantalonetas?)([^\n$]{0,60}?)\$\s?([\d.]{5,9})", re.I)
N = {"una": 1}


# 22/12 (…9838): «Tus 2 camisetas en talla L y 1 en talla XL quedan en $249.900» = 3 camisetas del mismo producto
# en dos tallas. Antes se saltaba por traer dos números; ahora se suman las cantidades.
RE_PARTE = re.compile(r"\b(\d)\s+(?:(camisetas?|pantalonetas?)\s+)?(?:en\s+|de\s+)?(?:la\s+)?(?:talla\s+)?"
                      r"(?:xxl|2\s?xl|xl|s|m|l)\b", re.I)


def _mezcla_tallas(texto):
    """(cantidad_total, producto, valor) si un solo producto viene repartido en tallas y con un solo precio."""
    if len(re.findall(r"\$\s?[\d.]{5,9}", texto)) != 1:
        return None
    antes, val = re.search(r"([^\n$]*)\$\s?([\d.]{5,9})", texto).groups()
    prods = {p.lower()[:3] for p in re.findall(r"camiset|pantalonet", antes, re.I)}
    partes = RE_PARTE.findall(antes)
    if len(prods) != 1 or len(partes) < 2 or not re.search(r"\by\b", antes):
        return None
    if len(re.findall(r"\d+", antes)) != len(partes):
        return None   # hay otros números (precios por unidad, fechas…): no se adivina
    prod = "camisetas" if "cam" in prods else "pantalonetas"
    return sum(int(n) for n, _ in partes), prod, int(val.replace(".", ""))


def esperado(texto, anterior=False):
    """(cantidad, producto, dicho, correcto) si es un pedido de UN producto (1-6 prendas) con precio que no cuadra."""
    if RE_ZONA_LEJANA.search(texto):
        return None   # total con aporte al flete de zona lejana
    mezcla = _mezcla_tallas(texto)
    lineas = RE_LINEA.findall(texto)
    prods = {p.lower()[:3] for _, p, _, _ in lineas}
    if mezcla:
        n, prod, val = mezcla
    elif len(lineas) != 1 or len(prods) != 1 or re.search(r"\d", lineas[0][2]):
        return None   # mezclas y varios renglones: los revisa la asesora con los Bloques 19/20
    else:
        n, prod, val = int(lineas[0][0]), lineas[0][1].lower(), int(lineas[0][3].replace(".", ""))
    tabla = CAM if prod.startswith("cam") else PAN
    if n not in tabla:
        return None
    bien = tabla[n]
    clave = "cam" if tabla is CAM else "pan"
    validos = {bien} | ({(CAM_ANT if tabla is CAM else PAN_ANT)[n]} if _tiene(anterior, clave) else set())
    if re.search(r"transfer", texto, re.I) and not re.search(r"al recibir|contra ?entrega", texto, re.I):
        validos.add(round(bien * 0.95))
        validos.add(round(bien * 0.95) // 5 * 5)
    if re.search(r"transfer", texto, re.I) and not re.search(r"al recibir|contra ?entrega", texto, re.I):
        validos |= {round(v * 0.95) for v in list(validos)} | {round(v * 0.95) // 5 * 5 for v in list(validos)}
    if any(abs(val - v) <= 5 for v in validos):
        return None
    if _tiene(anterior, clave):
        bien = (CAM_ANT if tabla is CAM else PAN_ANT)[n]   # 22/12: venía con el precio anterior
    return n, prod, val, bien


def mezcla_mal_registrada(texto, anterior=False):
    """23/12 (…2540): registró 3 camisetas + 3 pantalonetas en $379.800 (sumó los dos combos; son $356.838).
    (camisetas, pantalonetas, dicho, correcto) si el total de un pedido mezclado de hasta 6 no es el de la tabla."""
    if anterior or RE_ZONA_LEJANA.search(texto) or re.search(r"por mayor|\$\s?(45|38)\.000", texto, re.I):
        return None   # precio anterior, zona lejana o mayorista: no se adivina
    cam = {int(n) for n in re.findall(r"\b(\d+)\s+camisetas?\b", texto, re.I)}
    pan = {int(n) for n in re.findall(r"\b(\d+)\s+pantalonetas?\b", texto, re.I)}
    vals = [int(v.replace(".", "")) for v in re.findall(r"\$\s?(\d{2,3}\.\d{3})\b", texto)]
    if len(cam) != 1 or len(pan) != 1 or not vals:
        return None
    c, n = cam.pop(), pan.pop()
    if not (c and n and c + n <= 6):
        return None
    import promos
    bien = promos.precio_total(c, n)
    if any(abs(v - b) <= 10 for v in vals for b in (bien, bien * 0.95)):
        return None
    return c, n, max(vals), bien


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
        ant = precio_anterior(msgs)
        r = esperado(t, ant)
        mix = None if r else mezcla_mal_registrada(t, ant)
        if mix:
            r = (mix[0] + mix[1], f"prendas ({mix[0]} camisetas + {mix[1]} pantalonetas)", mix[2], mix[3])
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
    mezcla = _mezcla_tallas(texto)
    hallados = RE_CANT.findall(texto)
    if mezcla:
        n, prod, val = mezcla
    elif len({(n, p.lower()[:3]) for n, p, _, _ in hallados}) != 1 or re.search(r"\d", hallados[0][2]):
        return None
    else:
        n, prod, _, val = hallados[0]
        n, val = int(n), int(val.replace(".", ""))
    tabla = CAM if prod.lower().startswith("cam") else PAN
    if n not in tabla or abs(tabla[n] - val) <= 5:
        return None
    ant = CAM_ANT if tabla is CAM else PAN_ANT
    venia = _tiene(anterior, "cam" if tabla is CAM else "pan")
    if venia and abs(ant[n] - val) <= 5:
        return None   # cliente que ya venía con el precio anterior: se le respeta
    nombre = ("camiseta" if n == 1 else "camisetas") if tabla is CAM else ("pantaloneta" if n == 1 else "pantalonetas")
    # 22/12: al cliente que venía con el precio anterior se le corrige a ESE precio, no al nuevo
    precio = f"{(ant if venia else tabla)[n]:,}".replace(",", ".")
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
