#!/usr/bin/env python3
"""Semáforo automático para el asesor: la etiqueta «👀 Por revisar» se pone y se quita sola.

Regla del dueño (03/12): el asesor no debe quitar etiquetas a mano. La etiqueta queda SOLO en los chats que
necesitan a una persona, y se quita sola cuando el asesor escribe en el chat.

Se pone cuando, después del último mensaje del asesor, pasa algo de esto (en las últimas 48 h):
  · el cliente mandó dirección/datos de envío, eligió un pago o dice que ya pagó;
  · pidió video o videollamada, un asesor/persona, o tiene un reclamo, cambio o garantía;
  · es mayorista (pide por cantidad, docena, para revender);
  · el bot pasó el chat a una persona («en un momento te envío los datos para el pago»…);
  · el cliente lleva más de 15 min esperando y nadie le respondió.
Se quita cuando el asesor escribe en el chat (mensaje con `sentBy`), o cuando el chat lleva 48 h sin
movimiento (ese chat ya lo retoma el reenganche).

Los chats SIN LEER no se abren (abrirlos les quita el «no leído»): ese aviso ya lo da Logichat.

  python3 revision.py                 # muestra cuántos chats quedarían marcados (no cambia nada)
  python3 revision.py --aplicar       # limpia y deja el semáforo al día
"""
import argparse
import json
import os
import re
import time

import logichat

NOMBRE = "Por revisar"
VENCE_MS = 48 * 3600e3
ESPERA_MS = 15 * 60e3

RE_DIRECCION = re.compile(r"\b(calle|cll|cl|carrera|cra|kr|kra|diagonal|dg|transversal|tv|avenida|av|manzana|mz|"
                          r"barrio|apto|apartamento|torre|conjunto|vereda|casa)\b", re.I)
RE_PAGO = re.compile(r"transferen|\baddi\b|sistecr|link de pago|\bnequi\b|daviplata|bancolombia|\bpse\b|"
                     r"comprobante|ya (te |le )?(pagu|transfer|consign|envi[eé] el pago)|consignaci", re.I)
RE_PERSONA = re.compile(r"\basesor|\bpersona real|\bhumano|\bll[aá]m(e|en|ame|enme|eme)\b|\bllamada\b|"
                        r"no me (responden|contestan|han respondido)|reclamo|queja|devoluc|garant[ií]a|"
                        r"\bestafa|no (me )?ha llegado|no (me )?lleg[oó]|cambi(o|ar) (de )?(la |una |el )?(talla|prenda)",
                        re.I)
RE_VIDEO = re.compile(r"\bv[ií]deos?\b|videollamad|video ?llamad", re.I)
RE_MAYOR = re.compile(r"\bmayor(ista|eo)?\b|\bpor mayor\b|\bdocenas?\b|\brevend|para (mi |un )?(negocio|almac[eé]n|tienda)",
                      re.I)
RE_BOT_PASA = re.compile(r"en un momento te env[ií]o los datos|un asesor te|te comunico con|ya te confirmo|"
                         r"te confirmo en un momento|pidi[oó] video|te paso con", re.I)

RE_ACUSE = re.compile(r"(\W*(ok(ey|a)?|okis|gracias|muchas gracias|listo|s[ií]+|dale|bueno|vale|perfecto|"
                      r"de una|bien|am[eé]n|bendiciones|igualmente|👍|🙏|❤️|😊)\W*)*", re.I)


def texto(m):
    return (m.get("text") or m.get("transcription") or "").strip()


def es_asesor(m):
    return bool(m.get("fromMe") and m.get("sentBy"))


def es_cliente(m):
    return not (m.get("fromMe") or m.get("fromAI"))


def motivo(msgs, ahora=None):
    """Por qué el chat necesita a una persona ahora ('' si no la necesita)."""
    ahora = ahora or time.time() * 1000
    msgs = sorted(msgs, key=lambda m: m.get("ts") or 0)
    i = max((k for k, m in enumerate(msgs) if es_asesor(m)), default=-1)
    despues = [m for m in msgs[i + 1:] if ahora - (m.get("ts") or 0) < VENCE_MS]
    if not despues:
        return ""
    cli = " ".join(texto(m) for m in despues if es_cliente(m))
    bot = " ".join(texto(m) for m in despues if not es_cliente(m))
    if RE_PAGO.search(cli):
        return "pago"
    for k, m in enumerate(despues):   # respondió 2, 3 o 4 al menú «¿Cómo quieres pagar?»
        previo = next((x for x in reversed(despues[:k]) if not es_cliente(x)), {})
        if es_cliente(m) and re.fullmatch(r"[234]\W*", texto(m)) and "pagar" in texto(previo).lower():
            return "pago"
    if any(RE_DIRECCION.search(texto(m)) and re.search(r"\d{2}", texto(m)) for m in despues if es_cliente(m)):
        return "datos de envío"
    if RE_PERSONA.search(cli):
        return "pide asesor / reclamo"
    if RE_VIDEO.search(cli):
        return "video"
    if RE_MAYOR.search(cli):
        return "mayorista"
    if RE_BOT_PASA.search(bot):
        return "el bot lo pasó al asesor"
    ult = despues[-1]
    if es_cliente(ult) and ahora - (ult.get("ts") or 0) > ESPERA_MS and not RE_ACUSE.fullmatch(texto(ult)):
        return "cliente esperando respuesta"
    return ""


_LAB = {}


def etiqueta():
    if not _LAB:
        _, labels = logichat.request("GET", "/api/labels")
        lab = next((l for l in (labels or []) if NOMBRE in l.get("name", "")), None)
        if lab:
            _LAB.update(lab)
    return _LAB.get("id")


def poner_quitar(tel, contacto, poner):
    """Pone o quita la etiqueta. Devuelve 'pone', 'quita' o ''."""
    lab = etiqueta()
    if not lab:
        return ""
    labs = list(contacto.get("labels") or [])
    if poner == (lab in labs):
        return ""
    labs = labs + [lab] if poner else [x for x in labs if x != lab]
    campos = {"labels": labs, "updatedAt": int(time.time() * 1000)}
    if not poner and contacto.get("labelId") == lab:   # etiqueta principal del chat
        campos.update(labelId=labs[0] if labs else "", labelName="")
    st, _ = logichat.request("PATCH", f"/api/contacts/{tel}", campos)
    if st in (200, 201, 204):
        contacto["labels"] = labs
        return "pone" if poner else "quita"
    return ""


def actualizar(tel, contacto, msgs, aplicar=True):
    """Deja el semáforo al día para un chat ya abierto. Devuelve (accion, motivo)."""
    m = motivo(msgs)
    if not aplicar:
        lab = etiqueta()
        tiene = lab in (contacto.get("labels") or [])
        return ("pone" if m and not tiene else "quita" if tiene and not m else ""), m
    return poner_quitar(tel, contacto, bool(m)), m


def vencidos(convs, crm, aplicar=True, maximo=60):
    """Quita la etiqueta a los chats que llevan 48 h sin movimiento (sin abrirlos)."""
    lab = etiqueta()
    ahora = time.time() * 1000
    n = 0
    for c in convs:
        tel = c.get("from")
        contacto = {**c, **(crm.get(tel) or {})}
        if lab in (contacto.get("labels") or []) and ahora - (c.get("lastTs") or 0) > VENCE_MS:
            if n >= maximo:
                break
            if not aplicar or poner_quitar(tel, contacto, False):
                n += 1
    return n


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--aplicar", action="store_true")
    a = p.parse_args()
    from concurrent.futures import ThreadPoolExecutor
    lab = etiqueta()
    _, convs = logichat.request("GET", "/cliente/meta/conversations")
    convs = [c for c in (convs or []) if c.get("from")]
    _, data = logichat.request("GET", "/cliente/data")
    crm = (data or {}).get("crm_contacts") or {}
    con = [c for c in convs if lab in ((crm.get(c["from"]) or {}).get("labels") or c.get("labels") or [])]
    if a.aplicar:   # respaldo local (no se sube a GitHub) por si hay que volver a ponerlas
        os.makedirs("estado", exist_ok=True)
        json.dump([c["from"] for c in con], open(f"estado/respaldo-por-revisar-{int(time.time())}.json", "w"))
    viejos = vencidos(convs, crm, aplicar=a.aplicar, maximo=10 ** 6)
    ahora = time.time() * 1000
    recientes = [c for c in convs if ahora - (c.get("lastTs") or 0) <= VENCE_MS and not c.get("unread")]

    def uno(c):
        tel = c["from"]
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
        if st != 200 or not isinstance(msgs, list):
            return "", ""
        msgs = sorted(msgs, key=lambda m: m.get("ts") or 0)
        return actualizar(tel, {**c, **(crm.get(tel) or {})}, msgs, aplicar=a.aplicar)

    with ThreadPoolExecutor(max_workers=6) as ex:
        res = list(ex.map(uno, recientes))
    from collections import Counter
    acc = Counter(r[0] for r in res)
    mot = Counter(r[1] for r in res if r[1])
    sin_leer = sum(1 for c in convs if c.get("unread"))
    verbo = "" if a.aplicar else "(prueba) "
    print(f"{verbo}antes: {len(con)} chats con «{NOMBRE}» · quitadas por 48 h sin movimiento: {viejos} · "
          f"chats recientes revisados: {len(recientes)} → pone {acc['pone']}, quita {acc['quita']}")
    print(f"quedan por revisar ({sum(mot.values())}): " + ", ".join(f"{k} {v}" for k, v in mot.most_common()))
    print(f"sin leer (Logichat ya los muestra, no se abrieron): {sin_leer}")


if __name__ == "__main__":
    main()
