#!/usr/bin/env python3
"""Etiquetas automáticas para que el asesor no se pierda entre tantos chats.

Regla del dueño (04/12, reemplaza la del 03/12):
  · A TODO chat donde el cliente escribe algo nuevo se le pone «👀 Por revisar». La asesora la quita
    cuando lo revisa. Si ella misma escribe en el chat, se quita sola. Si el cliente vuelve a escribir
    después, se pone otra vez. Nunca se vence sola.
  · Además se ponen las etiquetas que el sistema puede interpretar (nunca las quita):
      🛒 Nuevo pedido — el pedido quedó registrado o el cliente mandó sus datos de envío
      🏠 Domicilio    — dirección en Bucaramanga y su área (Floridablanca, Girón, Piedecuesta) o pide domicilio
      💳 Pago         — eligió transferencia/Addi/Sistecrédito/link o dice que ya pagó
      🎥 Video        — pidió video o videollamada
      Mayorista       — compra por mayor / docena / para revender
      Cambio          — cambio, devolución, garantía o reclamo
Los chats sin leer se marcan sin abrirlos (abrirlos les quitaría el «no leído»).

  python3 revision.py              # prueba: cuántos chats marcaría (no cambia nada)
  python3 revision.py --aplicar    # marca ya los chats de las últimas horas
"""
import argparse
import re
import time

import logichat

POR_REVISAR = "👀 Por revisar"
NUEVAS = {"🛒 Nuevo pedido": "#22c55e", "🏠 Domicilio": "#0ea5e9", "💳 Pago": "#8b5cf6", "🎥 Video": "#ec4899"}

RE_DIRECCION = re.compile(r"\b(calle|cll|cl|carrera|cra|kr|kra|diagonal|dg|transversal|tv|avenida|av|manzana|mz|"
                          r"barrio|apto|apartamento|torre|conjunto|vereda|casa)\b", re.I)
RE_AREA_BGA = re.compile(r"bucaramanga|\bbga\b|floridablanca|gir[oó]n|piedecuesta|lebrija", re.I)
RE_PIDE_DOMICILIO = re.compile(r"\bdomicilio\b", re.I)
RE_REGISTRADO = re.compile(r"pedido qued[oó] registrado", re.I)
RE_PAGO = re.compile(r"transferen|\baddi\b|sistecr|link de pago|\bnequi\b|daviplata|bancolombia|\bpse\b|"
                     r"comprobante|ya (te |le )?(pagu|transfer|consign|envi[eé] el pago)|consignaci", re.I)
RE_VIDEO = re.compile(r"\bv[ií]deos?\b|videollamad|video ?llamad", re.I)
RE_MAYOR = re.compile(r"\bmayor(ista|eo)?\b|\bpor mayor\b|\bdocenas?\b|\brevend|para (mi |un )?(negocio|almac[eé]n|tienda)",
                      re.I)
RE_CAMBIO = re.compile(r"\bcambi(o|ar)\b.*\b(talla|prenda|pantalonet|camiset)|devoluc|garant[ií]a|reclamo|queja|"
                       r"defect|da[ñn]ad|no (me )?ha llegado|no (me )?lleg[oó]", re.I)


def texto(m):
    return (m.get("text") or m.get("transcription") or "").strip()


def es_cliente(m):
    return not (m.get("fromMe") or m.get("fromAI")) and m.get("type") not in ("system", "reaction")


def es_asesor(m):
    return bool(m.get("fromMe") and m.get("sentBy"))


_IDS = {}


def ids():
    """{nombre: id} de las etiquetas; crea las nuevas la primera vez."""
    if not _IDS:
        _, labels = logichat.request("GET", "/api/labels")
        _IDS.update({l["name"]: l["id"] for l in (labels or [])})
        for nombre, color in NUEVAS.items():
            if nombre not in _IDS:
                st, r = logichat.request("POST", "/api/labels", {"name": nombre, "color": color})
                for l in (r or {}).get("labels") or []:
                    _IDS[l["name"]] = l["id"]
    return _IDS


def _patch(tel, contacto, labs):
    st, _ = logichat.request("PATCH", f"/api/contacts/{tel}", {"labels": labs, "updatedAt": int(time.time() * 1000)})
    if st in (200, 201, 204):
        contacto["labels"] = labs
        return True
    return False


def poner(tel, contacto, nombres, aplicar=True):
    i = ids()
    labs = list(contacto.get("labels") or [])
    faltan = [i[n] for n in nombres if n in i and i[n] not in labs]
    if not faltan:
        return []
    if aplicar and not _patch(tel, contacto, labs + faltan):
        return []
    return [n for n in nombres if i.get(n) in faltan]


def quitar_por_revisar(tel, contacto, aplicar=True):
    lab = ids().get(POR_REVISAR)
    labs = list(contacto.get("labels") or [])
    if lab not in labs:
        return False
    return (not aplicar) or _patch(tel, contacto, [x for x in labs if x != lab])


def interpretar(msgs):
    """Etiquetas que se deducen de los mensajes dados."""
    cli = [texto(m) for m in msgs if es_cliente(m)]
    todo = " ".join(cli)
    salen = " ".join(texto(m) for m in msgs if not es_cliente(m))
    con_dir = [t for t in cli if RE_DIRECCION.search(t) and re.search(r"\d{2}", t)]
    out = []
    if con_dir or RE_REGISTRADO.search(salen):
        out.append("🛒 Nuevo pedido")
    if any(RE_AREA_BGA.search(t) for t in con_dir) or RE_PIDE_DOMICILIO.search(todo):
        out.append("🏠 Domicilio")
    if RE_PAGO.search(todo):
        out.append("💳 Pago")
    if RE_VIDEO.search(todo):
        out.append("🎥 Video")
    if RE_MAYOR.search(todo):
        out.append("Mayorista")
    if RE_CAMBIO.search(todo):
        out.append("Cambio")
    return out


def sin_abrir(tel, contacto, conv, estado, aplicar=True):
    """Chat sin leer: el cliente escribió y nadie lo ha visto → «Por revisar» sin abrirlo."""
    ts = conv.get("lastTs") or 0
    if not conv.get("unread") or ts <= estado.get("rev:" + tel, 0):
        return []
    estado["rev:" + tel] = ts
    return poner(tel, contacto, [POR_REVISAR], aplicar)


def actualizar(tel, contacto, msgs, estado, aplicar=True):
    """Chat ya abierto: «Por revisar» si hay mensaje nuevo del cliente, se quita si la asesora ya escribió
    después, y se agregan las etiquetas interpretadas de los mensajes nuevos. Devuelve lo que cambió."""
    msgs = sorted(msgs, key=lambda m: m.get("ts") or 0)
    ult_cli = max((m.get("ts") or 0 for m in msgs if es_cliente(m)), default=0)
    ult_ase = max((m.get("ts") or 0 for m in msgs if es_asesor(m)), default=0)
    cambios = []
    desde = estado.get("cls:" + tel, 0)
    hace_24h = time.time() * 1000 - 24 * 3600e3   # nunca reinterpretar historia vieja
    nuevos = [m for m in msgs if (m.get("ts") or 0) > max(desde, hace_24h)]
    if nuevos:
        cambios += poner(tel, contacto, interpretar(nuevos), aplicar)
        estado["cls:" + tel] = msgs[-1].get("ts") or 0
    if ult_cli > estado.get("rev:" + tel, 0) and ult_cli > ult_ase:
        estado["rev:" + tel] = ult_cli
        cambios += poner(tel, contacto, [POR_REVISAR], aplicar)
    elif ult_ase > ult_cli and ult_ase > estado.get("ase:" + tel, 0):
        estado["ase:" + tel] = ult_ase   # la asesora respondió: ya lo revisó
        if quitar_por_revisar(tel, contacto, aplicar):
            cambios.append("quita " + POR_REVISAR)
    return cambios


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--aplicar", action="store_true")
    p.add_argument("--horas", type=float, default=12)
    a = p.parse_args()
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor
    ids()
    _, convs = logichat.request("GET", "/cliente/meta/conversations")
    _, data = logichat.request("GET", "/cliente/data")
    crm = (data or {}).get("crm_contacts") or {}
    desde = time.time() * 1000 - a.horas * 3600e3
    recientes = [c for c in (convs or []) if c.get("from") and (c.get("lastTs") or 0) >= desde]
    estado = {}
    cuenta = Counter()

    def uno(c):
        tel = c["from"]
        contacto = {**c, **(crm.get(tel) or {})}
        if c.get("unread"):
            return sin_abrir(tel, contacto, c, estado, a.aplicar)
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
        if st != 200 or not isinstance(msgs, list):
            return []
        msgs = [m for m in msgs if (m.get("ts") or 0) >= desde]
        return actualizar(tel, contacto, msgs, estado, a.aplicar)

    with ThreadPoolExecutor(max_workers=6) as ex:
        for r in ex.map(uno, recientes):
            cuenta.update(r)
    print(("" if a.aplicar else "(prueba) ") + f"{len(recientes)} chats de las últimas {a.horas:g} h:")
    for k, v in cuenta.most_common():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
