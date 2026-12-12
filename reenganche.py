#!/usr/bin/env python3
"""Recupera chats fríos con la plantilla aprobada «promo_trio_retoma» (cuesta por mensaje en Meta).

  python3 reenganche.py               → muestra cuántos recibirían el mensaje (no envía nada)
  python3 reenganche.py --enviar      → envía (solo si la plantilla está APROBADA), 1 vez por número

Público: chats de los últimos 7 días, con la ventana de 24 h cerrada, que no compraron, sin asesor
asignado, con la IA encendida y que no hayan pedido no recibir promociones.
"""
import json
import os
import re
import sys
import time

import logichat

PLANTILLA = "promo_trio_retoma"
DIAS = 7
MAXIMO = int(os.environ.get("REENGANCHE_MAX", "500"))   # tope aprobado: ~500 mensajes
ENVIADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "estado", "reenganche-enviados.json")
ETAPAS_EXCLUIR = {"GestionarPedido", "Pagado", "Despacho", "Transito", "Entregado", "Liquidado", "Perdido"}


def publico():
    _, convs = logichat.request("GET", "/cliente/meta/conversations")
    _, data = logichat.request("GET", "/cliente/data")
    crm = data.get("crm_contacts", {}) if isinstance(data, dict) else {}
    ahora = time.time() * 1000
    enviados = json.load(open(ENVIADOS)) if os.path.exists(ENVIADOS) else {}
    lista = []
    for c in convs:
        tel = c.get("from") or ""
        if not tel.isdigit() or tel in enviados:
            continue
        k = crm.get(tel, {})
        edad_h = (ahora - (c.get("lastTs") or 0)) / 3.6e6
        if not (24 < edad_h < DIAS * 24):
            continue
        if (c.get("stageName") or k.get("stageName") or "") in ETAPAS_EXCLUIR:
            continue
        if k.get("iaDisabled") or c.get("closed"):   # (11/12) la asesora asignada por el reparto no excluye
            continue
        if re.search(r"\b(no|stop|basta)\b", (c.get("lastMsg") or "").strip().lower()) and len(c.get("lastMsg") or "") < 12:
            continue
        lista.append((c.get("lastTs") or 0, tel))
    lista.sort(reverse=True)   # primero los más recientes
    return [t for _, t in lista][:MAXIMO], enviados


def main():
    franja = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--si-hora=")), "")
    if franja:
        desde, hasta = (int(x) for x in franja.split("-"))
        hora = time.gmtime(time.time() - 5 * 3600).tm_hour   # hora de Colombia (UTC-5)
        if not (desde <= hora < hasta):
            print(f"Fuera de la franja {franja} h (son las {hora} h en Colombia): no se envía.")
            return
        marca = os.path.join(os.path.dirname(ENVIADOS), "reenganche-hecho.txt")
        if os.path.exists(marca):
            print("El reenganche ya se hizo; no se repite.")
            return
    lista, enviados = publico()
    print(f"Recibirían la plantilla: {len(lista)} chats")
    if "--enviar" not in sys.argv:
        return
    _, t = logichat.request("GET", "/cliente/meta/templates")
    tpls = t if isinstance(t, list) else (t.get("data") or t.get("templates") or [])
    estado = next((x.get("status") for x in tpls if x.get("name") == PLANTILLA), None)
    if estado != "APPROVED":
        print(f"La plantilla {PLANTILLA} no está aprobada todavía (estado: {estado}).")
        return
    ok = fallo = 0
    os.makedirs(os.path.dirname(ENVIADOS), exist_ok=True)
    for tel in lista:
        st, r = logichat.request("POST", "/cliente/meta/templates/send",
                                 {"to": tel, "templateName": PLANTILLA, "language": "es", "components": []})
        bien = st == 200 and isinstance(r, dict) and r.get("ok")
        ok, fallo = ok + bien, fallo + (not bien)
        enviados[tel] = int(time.time()) if bien else f"error {st}"
        json.dump(enviados, open(ENVIADOS, "w"))
        time.sleep(1)
    print(f"Enviadas: {ok} · fallidas: {fallo}")
    if franja and ok:
        open(os.path.join(os.path.dirname(ENVIADOS), "reenganche-hecho.txt"), "w").write(str(int(time.time())))


if __name__ == "__main__":
    main()
