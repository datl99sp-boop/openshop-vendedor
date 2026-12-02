"""Vitrina automática: envía fotos del catálogo de Drive directamente al chat.

Cuando el bot comparte el enlace de un catálogo (carpeta de Drive), el sistema envía al cliente
N fotos numeradas de esa carpeta ("Diseño 1", "Diseño 2"...) para que no tenga que salir de WhatsApp,
y le pide que responda con los números que le gustan. El cotizador entiende «1, 3 y 5» como 3 prendas.

Configuración: VITRINA_FOTOS (por defecto 6). Se activa con --vitrina.
"""
import json
import os
import random
import re
import time
import urllib.request

import logichat

N_FOTOS = int(os.environ.get("VITRINA_FOTOS", "6"))
CACHE_S = 6 * 3600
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
    return f"https://lh3.googleusercontent.com/d/{file_id}=w900"


def elegir(fotos, n, semilla):
    rnd = random.Random(semilla)
    return rnd.sample(fotos, min(n, len(fotos)))


def enviar_vitrina(tel, folder_ids, producto, talla):
    """Envía las fotos numeradas y el mensaje de cierre. Devuelve la lista enviada [(n, file_id, nombre)]."""
    fotos = [f for fid in folder_ids for f in fotos_carpeta(fid)]
    if not fotos:
        return []
    elegidas = elegir(fotos, N_FOTOS, f"{tel}-{int(time.time() // 86400)}")
    enviadas = []
    for i, (fid, nombre) in enumerate(elegidas, 1):
        st, r = logichat.request("POST", f"/cliente/meta/send/{tel}",
                                 {"to": tel, "mediaUrl": url_foto(fid), "mediaType": "image",
                                  "text": f"Diseño {i}"})
        if st == 200 and isinstance(r, dict) and r.get("ok", True):
            enviadas.append((i, fid, nombre))
        time.sleep(1)
    if enviadas:
        talla_txt = f" en talla {talla}" if talla else ""
        logichat.request("POST", f"/cliente/meta/send/{tel}", {"to": tel, "text": (
            f"Te dejo algunos de nuestros {producto}{talla_txt} por aquí 👆 "
            "¿Cuáles te gustan? Respóndeme con los números (por ejemplo: 1, 3 y 5) "
            "o mándame captura de los que veas en el catálogo completo 📸")})
    return enviadas


RE_NUMEROS = re.compile(r"(?:dise[ñn]o|la|el|n[uú]mero|#)?\s*\b([1-9])\b")


def numeros_elegidos(texto, maximo):
    """«quiero la 1, 3 y 5» → {1, 3, 5}. Solo números de diseños enviados."""
    t = texto.lower()
    if not re.search(r"\d", t) or re.search(r"\d{2,}", t):
        return set()
    return {int(n) for n in RE_NUMEROS.findall(t) if 1 <= int(n) <= maximo}


RE_PIDE_FOTOS = re.compile(
    r"(m[aá]nd|env[ií]|p[aá]s|comp[aá]rt|ense[ñn]|mu[eé]str)\w*\s+(me\s+|nos\s+)?(unas?\s+|las\s+|algunas\s+|m[aá]s\s+)?fotos?"
    r"|tien(es|en) fotos|hay fotos|ver (las |unas )?fotos|fotos (por ?fa|por favor|de (los|las) dise)"
    r"|no (me )?(abre|carga|sirve|funciona) (el )?(link|enlace|cat[aá]logo|drive)|no puedo (abrir|ver) (el )?(link|enlace|cat[aá]logo)",
    re.I)


def evaluar(tel, contacto, msgs, estado, catalogos, ahora=None):
    """¿El cliente acaba de pedir fotos? Devuelve (folder_ids, producto, talla, ts_pedido) o None."""
    ahora = ahora or time.time()
    if not tel.isdigit() or contacto.get("iaDisabled"):
        return None
    cliente = [m for m in msgs if not (m.get("fromAI") or m.get("fromMe"))]
    if not cliente:
        return None
    ult = cliente[-1]
    texto = (ult.get("text") or ult.get("transcription") or "")
    if not RE_PIDE_FOTOS.search(texto) or estado.get("vit:" + tel, 0) >= (ult.get("ts") or 0):
        return None
    if ahora - (ult.get("ts") or 0) / 1000 > 3600:
        return None
    if any(m.get("fromMe") and not m.get("fromAI") and ahora - (m.get("ts") or 0) / 1000 < 1800 for m in msgs):
        return None
    producto, talla = "", ""
    for m in msgs:
        if m.get("fromAI") or m.get("fromMe"):
            for fid in re.findall(r"folders/([\w-]+)", m.get("text") or ""):
                if fid in catalogos:
                    producto, t = catalogos[fid]
                    talla = t or talla
    todo = " ".join((m.get("text") or m.get("transcription") or "").lower() for m in cliente)
    if not producto:
        producto = "pantalonetas" if "pantalonet" in todo else "camisetas" if "camiset" in todo else ""
    if not producto:
        return None
    if talla:
        carpetas = [f for f, (p, t) in catalogos.items() if p == producto and t == talla]
    else:
        carpetas = [f for f, (p, t) in catalogos.items() if p == producto and t]
    return carpetas, producto, talla, ult.get("ts") or 0
