"""Respaldo del catálogo: si el cliente pidió el catálogo y en 2 minutos nadie le mandó el enlace, se lo manda el sistema.

Regla del dueño (12/12): «le pidieron el catálogo y no mandó el link: eso es fatal, es lo más importante».
Casos reales (11/12): el mensaje del anuncio («Quiero el catálogo de pantalonetas») llegaba junto con un audio o
una pregunta («¿a cómo por media docena?») y el bot de Logichat respondía SOLO eso, sin el enlace.
No actúa si: la asesora tiene el chat (IA apagada) o ya escribió, ya salió un enlace de Drive o fotos después del
pedido, pide al por mayor / dama / niños / algo que no vendemos (eso lo maneja el bot con su regla), o ya se le
mandó este respaldo en las últimas 3 horas.
"""
import re
import time

import cotizador

CAMISETAS = "https://drive.google.com/drive/folders/1176RBml-iZ8YWebqljY6ZEgiHbsrBlX8"
PANTALONETAS = "https://drive.google.com/drive/folders/1NRKi64OJZX-moYbtIEI-VIxilm6RSSy2"
# Texto oficial del dueño (12/12) para pantalonetas.
MENSAJE_PANTALONETAS = (
    "¡Hola! Soy {asesora}, de OpenShop 👋🩳\n\n"
    "Te ayudo a elegir tu talla y armar tu pedido. Puedes combinar las pantalonetas que más te gusten:\n\n"
    "1 por $99.900\n2 por $139.900\n⭐ 3 por $179.900 — el pack más elegido\n4 por $219.900\n5 por $259.900\n6 por $299.900\n\n"
    "🚚 Envío gratis en Colombia\n💵 Pagas cuando recibes\n\n"
    "📲 Mira el catálogo aquí:\n" + PANTALONETAS + "\n\n"
    "Envíame tu talla y las fotos de tus favoritas para confirmarte disponibilidad. Si no puedes abrir el catálogo, "
    "dime tu talla y te envío las opciones por aquí.\n\n"
    "También podemos mostrarte la tela y los acabados por videollamada desde nuestra tienda o bodega 😊")
GENERAL = "https://drive.google.com/drive/folders/1ZLjxdOJeHWhV7LaFEFw0MbyH1s5yOUhI"
# Texto oficial del dueño (12/12) para camisetas; precios del 21/12.
MENSAJE_CAMISETAS = (
    "🔥 ¡ARMA TU COMBO DE CAMISETAS PREMIUM!\n\n"
    "🇵🇪 Algodón peruano de 220/225 gramos.\nCombina las referencias que más te gusten.\n\n"
    "👕 1 por $109.900\n👕 2 por $159.900\n🔥 3 por $199.900\n👕 4 por $249.900\n👕 5 por $289.900\n👕 6 por $339.900\n\n"
    "🚚 Envío GRATIS a toda Colombia.\n💵 Pago contraentrega.\n💳 5% de descuento pagando por transferencia.\n\n"
    "📲 Mira nuestro catálogo general:\n" + GENERAL + "\n\nEnvíanos tu talla y las fotos de tus favoritas.")
ESPERA_S = 120          # tiempo que se le da al bot para responder
MAX_S = 30 * 60         # pedidos más viejos ya no se atienden por aquí

_CAT = r"cat[aá]l[oa]?go|catalog|cat[aá]lago"
RE_PIDE_CAT = re.compile(
    rf"(quiero|quisiera|me gustar[ií]a|deseo|necesito|puedo)\s+(ver\s+)?(el|un|su|los)?\s*({_CAT})"
    rf"|(m[aá]nd|env[ií]|p[aá]s|regal|reg[aá]l|compart|comp[aá]rt|facilit|mostr|mu[eé]str)\w*\s*(me|nos)?\s*(el|un|su)?\s*({_CAT})"
    rf"|tien(e|es|en)\s+(un\s+|el\s+)?({_CAT})|^\W*(el\s+|un\s+)?({_CAT})\W*$|({_CAT})\s*(por\s*fa\w*|pls|porfa)",
    re.I)
RE_NO_ES_PEDIDO = re.compile(rf"(en|del|vi|mir[oé]|revis[oé]|ya vi|ya mir)\s+(el\s+)?({_CAT})", re.I)
RE_FUERA = re.compile(r"mayor|mayorista|dama|mujer|niñ[oa]s?|infantil|su[eé]ter|bu[sz]o|chaqueta|jeans?\b(?!,?\s*\d)|"
                      r"pantal[oó]n\b|zapat|tenis|gorra|manga larga|polo|botones|formal", re.I)
RE_ENLACE = re.compile(r"drive\.google|openshopcol\.com|wa\.me/", re.I)


def nombre_asesora(contacto):
    """Regla del dueño (14/12): el saludo lleva el nombre de la asesora del chat (Yasly o Ximena)."""
    n = str((contacto or {}).get("advisorName") or "").strip().split(" ")[0]
    return n if n in ("Yasly", "Ximena") else "Yasly"


def pantalonetas(contacto):
    return MENSAJE_PANTALONETAS.replace("{asesora}", nombre_asesora(contacto))


def _texto(m):
    return (m.get("text") or m.get("transcription") or m.get("caption") or "").strip()


def evaluar(tel, contacto, msgs, estado, ahora=None):
    """Devuelve el texto a enviar, o None."""
    ahora = ahora or time.time()
    if contacto.get("iaDisabled") or ahora - estado.get("catg:" + tel, 0) < 3 * 3600:
        return None
    msgs = sorted(msgs, key=lambda m: m.get("ts") or 0)
    pedido = None
    for m in msgs:
        if m.get("fromAI") or m.get("fromMe"):
            continue
        t = _texto(m)
        if RE_PIDE_CAT.search(t) and not RE_NO_ES_PEDIDO.search(t):
            pedido = m
    if not pedido:
        return None
    edad = ahora - (pedido.get("ts") or 0) / 1000
    if edad < ESPERA_S or edad > MAX_S:
        return None
    # todo lo que pidió en esa ráfaga (2 min) cuenta para saber qué producto y si es algo que no vendemos
    rafaga = " ".join(_texto(m) for m in msgs if not (m.get("fromAI") or m.get("fromMe"))
                      and abs((m.get("ts") or 0) - pedido["ts"]) < 120000).lower()
    rafaga_sin_anuncio = rafaga.replace("camisetas para", "")
    if RE_FUERA.search(rafaga_sin_anuncio):
        return None
    despues = [m for m in msgs if (m.get("ts") or 0) > pedido["ts"] and (m.get("fromAI") or m.get("fromMe"))]
    if any(RE_ENLACE.search(_texto(m)) or m.get("type") == "image" for m in despues):
        return None
    if any(m.get("fromMe") and not m.get("fromAI") and not cotizador.es_del_sistema(m) for m in despues):
        return None   # una asesora ya está escribiendo
    if any(m.get("fromMe") and not m.get("fromAI") and not cotizador.es_del_sistema(m)
           and 0 <= pedido["ts"] - (m.get("ts") or 0) < 30 * 60 * 1000 for m in msgs):
        return None   # la asesora estaba atendiendo este chat hace poco
    pant, cam = "pantalonet" in rafaga, bool(re.search(r"camis", rafaga))   # «camisas» = camisetas (Bloque 51)
    if pant and not cam:
        return pantalonetas(contacto)
    if cam and not pant:
        return MENSAJE_CAMISETAS
    return ("Aquí tienes los catálogos 👇\n\n👕 Camisetas:\n" + CAMISETAS + "\n\n🩳 Pantalonetas:\n" + PANTALONETAS +
            "\n\n🔥 Camisetas 3 por $199.900 · Pantalonetas 3 por $179.900, con envío gratis y pagas al recibir."
            "\n\n¿Qué talla usas? 😉")
