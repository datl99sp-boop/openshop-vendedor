#!/usr/bin/env python3
"""Descarga los chats con actividad en las últimas N horas para la autorrevisión diaria.

  python3 descargar_dia.py --horas 24 --salida estado/dia.json

Regla del dueño: NUNCA abre un chat sin leer (abrirlo lo marca como leído y el asesor no lo vería).
El archivo queda en estado/ (carpeta que no se sube a GitHub: tiene teléfonos y mensajes).
"""
import argparse
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor

import logichat


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--horas", type=float, default=24)
    p.add_argument("--salida", default="estado/dia.json")
    a = p.parse_args()
    desde = (time.time() - a.horas * 3600) * 1000
    _, convs = logichat.request("GET", "/cliente/meta/conversations")
    activos = [c for c in convs if c.get("from") and (c.get("lastTs") or 0) >= desde]
    leer = [c for c in activos if not (c.get("unread") or 0)]
    _, data = logichat.request("GET", "/cliente/data")
    crm = (data or {}).get("crm_contacts") or {}
    if isinstance(crm, list):
        crm = {str(c.get("id") or c.get("phone") or ""): c for c in crm}

    def bajar(c):
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{c['from']}")
        return c["from"], sorted(msgs if st == 200 and isinstance(msgs, list) else [], key=lambda m: m.get("ts") or 0)

    with ThreadPoolExecutor(max_workers=6) as ex:
        msgs = dict(ex.map(bajar, leer))
    os.makedirs(os.path.dirname(a.salida) or ".", exist_ok=True)
    json.dump({"desde": desde, "msgs": msgs, "convs": {c["from"]: c for c in activos},
               "crm": {t: crm.get(t, {}) for t in msgs}}, open(a.salida, "w"))
    print(f"{len(activos)} chats activos en {a.horas:g} h · {len(leer)} leídos y descargados · "
          f"{len(activos) - len(leer)} sin leer (no se abrieron)")


if __name__ == "__main__":
    main()
