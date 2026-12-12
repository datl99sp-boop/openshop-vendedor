"""Vitrina automática: envía fotos del catálogo de Drive directamente al chat.

Cuando el bot comparte el enlace de un catálogo (carpeta de Drive), el sistema envía al cliente
N fotos numeradas de esa carpeta ("Diseño 1", "Diseño 2"...) para que no tenga que salir de WhatsApp,
y le pide que responda con los números que le gustan. El cotizador entiende «1, 3 y 5» como 3 prendas.

Configuración: VITRINA_FOTOS (por defecto 6). Se activa con --vitrina.
"""
import base64
import json
import os
import random
import re
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import logichat

N_FOTOS = int(os.environ.get("VITRINA_FOTOS", "0"))   # 0 = todas las fotos de la carpeta
CACHE_S = 0   # el Drive cambia todos los días: se lee en el momento de cada envío, nunca se guarda
_cache = {}


def fotos_carpeta(folder_id):
    """Lista (id, nombre) de las imágenes de una carpeta pública de Drive."""
    hit = _cache.get(folder_id)
    if hit and time.time() - hit[0] < CACHE_S:
        return hit[1]
    url = f"https://drive.google.com/embeddedfolderview?id={folder_id}"
    html = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}),
                                  timeout=30).read().decode("utf-8", "ignore")
    items = re.findall(r'/file/d/([\w-]{20,})/view.*?flip-entry-title">([^<]+)<', html, re.S)
    vistos, fotos = set(), []
    for fid, nombre in items:
        if fid not in vistos:
            vistos.add(fid)
            fotos.append((fid, nombre.strip()))
    _cache[folder_id] = (time.time(), fotos)
    return fotos


def url_foto(file_id):
    return f"https://lh3.googleusercontent.com/d/{file_id}=w900-rj"   # JPG liviano (~100 KB)


def foto_base64(file_id):
    r = urllib.request.urlopen(urllib.request.Request(url_foto(file_id), headers={"User-Agent": "Mozilla/5.0"}),
                               timeout=30)
    return "data:image/jpeg;base64," + base64.b64encode(r.read()).decode()


def elegir(fotos, n):
    """Todas las fotos (o las primeras n), en el orden de la carpeta, sin repetir."""
    vistos, unicas = set(), []
    for fid, nombre in fotos:
        if fid not in vistos:
            vistos.add(fid)
            unicas.append((fid, nombre))
    return unicas if not n else unicas[:n]


def _enviar_foto(tel, i, fid):
    """Logichat solo envía imágenes como adjunto en base64; el texto va como pie de foto."""
    for _ in range(2):
        try:
            data = foto_base64(fid)
        except Exception:  # noqa: BLE001
            time.sleep(2)
            continue
        st, r = logichat.request("POST", f"/cliente/meta/send/{tel}",
                                 {"to": tel, "text": f"Diseño {i}",
                                  "media": {"type": "image", "name": f"diseno-{i}.jpg", "data": data}})
        if st == 200 and isinstance(r, dict) and r.get("ok", True) and not r.get("windowClosed"):
            return True
        time.sleep(2)
    return False


def enviar_vitrina(tel, folder_ids, producto, talla):
    """Envía TODAS las fotos numeradas de la(s) carpeta(s) y el mensaje de cierre.
    Devuelve la lista enviada [(n, file_id, nombre)]; la numeración queda fija para ese chat."""
    fotos = elegir([f for fid in folder_ids for f in fotos_carpeta(fid)], N_FOTOS)
    if not fotos:
        return []
    talla_txt = f" en talla {talla}" if talla else ""
    # Mientras llegan las fotos, el bot de Logichat se calla: si no, se inventa listas «Diseño 1, 2…».
    logichat.request("POST", "/cliente/contact-ia", {"contactId": tel, "iaDisabled": True})
    try:
        return _enviar_todo(tel, fotos, producto, talla_txt)
    finally:
        logichat.request("POST", "/cliente/contact-ia", {"contactId": tel, "iaDisabled": False})


def _enviar_todo(tel, fotos, producto, talla_txt):
    logichat.request("POST", f"/cliente/meta/send/{tel}", {"to": tel, "text": (
        f"¡Claro! 📸 Te mando todos los diseños de {producto}{talla_txt} que tenemos hoy. Van numerados 👇")})
    numeradas = [(i, fid, nombre) for i, (fid, nombre) in enumerate(fotos, 1)]
    with ThreadPoolExecutor(max_workers=3) as ex:
        ok = list(ex.map(lambda x: _enviar_foto(tel, x[0], x[1]), numeradas))
    enviadas = [x for x, bien in zip(numeradas, ok) if bien]
    if enviadas:
        logichat.request("POST", f"/cliente/meta/send/{tel}", {"to": tel, "text": (
            "¿Cuáles te gustan? 😊\n\nRespóndeme con los números, por ejemplo: 3, 15 y 22\n\n"
            "Y te digo el total con envío gratis 🚚")})
    return enviadas


def numeros_elegidos(texto, maximo):
    """«quiero la 3, 15 y 22» → {3, 15, 22}. Solo números de diseños enviados; ignora tallas, precios y teléfonos."""
    t = texto.lower()
    # «1.1», «1:1», «AAA» son preguntas de calidad, no números de diseño
    if re.search(r"\b\d\s*[.:]\s*\d\b|\baaa\+?\b|r[eé]plica|original", t):
        return set()
    t = re.sub(r"talla\s*\d+|jean\s*\d+|\$\s*[\d.]+|\d{4,}|\d+\s*(mil|k)\b", " ", t)
    return {int(n) for n in re.findall(r"\b(\d{1,3})\b", t) if 1 <= int(n) <= maximo}


RE_PIDE_FOTOS = re.compile(
    r"(m[aá]nd|man\s*d|env[ií]|p[aá]s|comp[aá]rt|ense[ñn]|mu[eé]str|mostr|regal|reg[aá]l|facilit|regalar)\w*\s*(me|nos)?\s*(unas?\s+|las\s+|los\s+|algunas\s+|m[aá]s\s+)?f+o+t+[oiu]"
    r"|(espero|esperando|y) (las |los )?fot[oi]|quiero ver (las |unas )?fot[oi]|me (regalas|das|pasas|mandas|env[ií]as) (las |unas )?fot[oi]"
    r"|tien(es|en) fotos|hay fotos|ver (las |unas )?fotos|fotos? (por ?fa|por favor|de (los|las) dise)|^\s*fot[oi]\w*\s*[?!.]*\s*$"
    r"|no (me )?(abre|carga|sirve|funciona|deja)\b|no puedo (abrir|ver) (el )?(link|enlace|cat[aá]logo)"
    # Regla del dueño: si pide las fotos, se le mandan TODAS las de su talla. Más formas de pedirlas:
    r"|quiero (ver )?(las |unas )?(fotos|im[aá]genes)|fotos? de (la talla|talla|las (camisetas|pantalonetas|[sml]|xl|xxl)\b|los dise)"
    r"|(m[aá]nd|env[ií]|p[aá]s|reg[aá]l|comp[aá]rt|mostr|mu[eé]str)\w*\s*(me|nos)?\s*(las |unas |los )?im[aá]gen"
    r"|tien\w* (fotos|im[aá]genes)|no tengo drive|no (me )?(abre|sale) (el )?drive"
    r"|(m[aá]nd|env[ií]|p[aá]s|mostr|mu[eé]str)\w*.{0,30}\bpor (aqu[ií]|ac[aá]|(el |este )?(chat|whats\w*))",
    re.I)
# El cliente avisa que ÉL ya mandó fotos (no está pidiendo): no se dispara la vitrina.
RE_YA_MANDE = re.compile(r"\b(ya|te|le)\s+(las\s+|unas\s+)?(mand[eéo]|env[ií][eéo]|pas[eéo])\w*\s+(las |unas )?fotos|\b(mandé|envié|pasé)\s+(las |unas )?fotos|ya te (las )?(mand|envi)|\bte (las )?(mando|env[ií]o|paso)\b", re.I)


def evaluar(tel, contacto, msgs, estado, catalogos, ahora=None):
    """¿El cliente acaba de pedir fotos? Devuelve (folder_ids, producto, talla, ts_pedido) o None."""
    ahora = ahora or time.time()
    if not logichat.es_whatsapp(tel) or contacto.get("iaDisabled"):
        return None
    cliente = [m for m in msgs if not (m.get("fromAI") or m.get("fromMe"))]
    if not cliente:
        return None
    ya = estado.get("vit:" + tel, 0)
    pedidos = [m for m in cliente if (m.get("ts") or 0) > ya
               and RE_PIDE_FOTOS.search(m.get("text") or m.get("transcription") or "")
               and not RE_YA_MANDE.search(m.get("text") or m.get("transcription") or "")]
    ult = pedidos[-1] if pedidos else cliente[-1]
    ts_ult = ult.get("ts") or 0
    pide_ahora = bool(pedidos)
    pendiente = estado.get("vitpend:" + tel, 0) > ya
    if not (pide_ahora or pendiente):
        return None
    # Si ya se le mandaron las fotos hace menos de 30 min, no se repiten (puede estar esperando que carguen).
    ult_vitrina = (estado.get("vitn:" + tel) or {}).get("ts", 0)
    if ahora * 1000 - ult_vitrina < 30 * 60 * 1000:
        estado["vit:" + tel] = ts_ult
        return None
    if ahora - max(ts_ult, estado.get("vitpend:" + tel, 0)) / 1000 > 3 * 3600:
        return None
    if any(m.get("fromMe") and not m.get("fromAI") and ahora - (m.get("ts") or 0) / 1000 < 1800
           and not __import__("cotizador").es_del_sistema(m) for m in msgs):
        return None
    producto, talla = "", ""
    for m in msgs:
        if m.get("fromAI") or m.get("fromMe"):
            enlaces = [catalogos[f] for f in re.findall(r"folders/([\w-]+)", m.get("text") or "") if f in catalogos]
            if len({p for p, _ in enlaces}) > 1:
                continue   # mensaje con los dos catálogos: no dice cuál quiere (12/12, …7584 recibió pantalonetas)
            for p, t in enlaces:
                producto, talla = p, (t or talla)
    todo = " ".join((m.get("text") or m.get("transcription") or "").lower() for m in cliente)
    # Lo que el cliente dijo en sus últimos mensajes manda sobre el último enlace que se le compartió.
    reciente = " ".join((m.get("text") or m.get("transcription") or "").lower() for m in cliente[-5:])
    dice_p, dice_c = "pantalonet" in reciente, bool(re.search(r"camis", reciente))
    if dice_p != dice_c:
        nuevo = "pantalonetas" if dice_p else "camisetas"
        if nuevo != producto:
            producto, talla = nuevo, ""
    if not producto:
        producto = "pantalonetas" if "pantalonet" in todo else "camisetas" if "camiset" in todo else ""
    if not producto:
        return None
    if not talla:
        # Mensaje por mensaje (del más nuevo al más viejo): una «S» sola solo cuenta como talla si va sola.
        talla = next((t for t in (talla_en_texto(m.get("text") or m.get("transcription") or "", producto)
                                  for m in reversed(cliente[-4:])) if t), "")
    if not talla:
        # Sin talla serían cientos de fotos: se espera a que el bot pregunte y el cliente la diga.
        if pide_ahora:
            estado["vitpend:" + tel] = ts_ult
        return None
    carpetas = [f for f, (p, t) in catalogos.items() if p == producto and t == talla]
    return carpetas, producto, talla, max(ts_ult, estado.get("vitpend:" + tel, 0))


JEAN_A_TALLA = {"30": "S", "32": "M", "34": "L", "36": "XL", "38": "XXL"}


def talla_en_texto(texto, producto):
    """Talla dicha por el cliente: «talla M», «soy L», «xl», «2xl», o jean 30-38 (solo pantalonetas)."""
    t = " " + texto.lower() + " "
    # «2XL», «2 XL», «2 xl», «XX L», «doble XL», «2X» = XXL (regla del dueño 06/12: 2XL y XXL son lo mismo)
    if re.search(r"\b(xxl|2\s*x\s*l|xx\s*l|doble\s*x\s*l|2x)\b", t):
        return "XXL"
    m = re.search(r"(?<![\w])(talla\s*|soy\s+|la\s+|en\s+)?(xl|l|m|s)\b(?!\w)", t)
    if m and (m.group(1) or len(texto.strip()) <= 4):
        talla = m.group(2).upper()
        return "M" if (talla == "S" and producto == "camisetas") else talla
    j = re.search(r"\b(30|32|34|36|38)\b", t)
    if j and producto == "pantalonetas":
        return JEAN_A_TALLA[j.group(1)]
    return ""


# ── Chats SIN LEER (punto verde) ─────────────────────────────────────────────────────────────────────
# Regla del dueño (06/12): un chat sin leer NUNCA se abre. Antes, si el cliente pedía las fotos en un chat
# sin leer, el bot de Logichat le decía «ya te mando las fotos» y no llegaba nada hasta que la asesora abría
# el chat (12/12, …7540: 37 min esperando). Ahora se decide con las VISTAS PREVIAS de la lista de chats
# (alertas.ventas_sin_leer las guarda en estado["previa:"+tel]); enviar no abre el chat.
# Seguro: después del primer envío se revisa que el chat siga sin leer; si el envío le quitó el punto verde,
# esta función se apaga sola (estado["vitsl:off"]) y queda en el registro.

# Pide fotos de algo que este chat no vende (suéter, buso, jean...): el bot le da la tienda, no se mandan camisetas.
RE_OTRO_PRODUCTO = re.compile(r"su[eé]ter|sueter|bu[sz][oó]n?|chaqueta|chompa|hoodie|jeans?\b(?!,?\s*(talla\s*)?\d)|pantal[oó]n\b|zapat|tenis|gorra|"
                              r"manga larga|camisas? (de botones|formal|manga)|bermuda|perfume|reloj|dama|mujer", re.I)


def evaluar_sin_leer(tel, estado, catalogos, ahora=None):
    """Con las vistas previas de un chat sin leer: (carpetas, producto, talla, ts_pedido) o None."""
    ahora = ahora or time.time()
    if estado.get("vitsl:off") or not logichat.es_whatsapp(tel):
        return None
    previas = [(ts, t) for ts, t in estado.get("previa:" + tel, []) if ahora - ts < 3 * 3600]
    ya = estado.get("vit:" + tel, 0) / 1000
    if (estado.get("vitn:" + tel) or {}).get("ts", 0) / 1000 > ahora - 3 * 3600:
        return None   # ya se le mandaron las fotos en estas 3 horas
    pedidos = [ts for ts, t in previas if ts > ya and RE_PIDE_FOTOS.search(t) and not RE_YA_MANDE.search(t)
               and not RE_OTRO_PRODUCTO.search(t)]
    if not pedidos:
        return None
    todo = " ".join(t.lower() for _, t in previas)
    producto = "pantalonetas" if "pantalonet" in todo else "camisetas" if re.search(r"camis", todo) else ""
    if not producto:
        return None
    talla = next((x for x in (talla_en_texto(t, producto) for _, t in reversed(previas)) if x), "")
    if not talla:
        return None   # el bot le pregunta la talla; cuando la diga, la siguiente vista previa la trae
    carpetas = [f for f, (p, t) in catalogos.items() if p == producto and t == talla]
    if not carpetas:
        return None
    return carpetas, producto, talla, int(max(pedidos) * 1000)


def sigue_sin_leer(tel):
    st, convs = logichat._crudo("GET", "/cliente/meta/conversations")
    if isinstance(convs, dict):
        convs = convs.get("conversations") or []
    if st != 200 or not isinstance(convs, list):
        return None
    return next((bool(c.get("unread")) for c in convs if c.get("from") == tel), None)
