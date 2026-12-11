#!/usr/bin/env python3
"""Cliente mínimo para la API interna de Logichat (gestor.logichatplus.com).

La clave se lee de la variable de entorno LOGICHAT_LICENSE_KEY; nunca se guarda en este archivo.

Uso:
  python3 logichat.py check              # prueba la conexión (solo lectura)
  python3 logichat.py get /api/labels    # GET de cualquier endpoint
  python3 logichat.py resumen            # etapas, etiquetas, asesores, reglas y flujos
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("LOGICHAT_BASE", "https://gestor.logichatplus.com")

READ_ENDPOINTS = [
    "/api/stages",
    "/api/labels",
    "/api/advisors",
    "/api/followup-rules",
    "/api/flows",
    "/api/scheduled",
    "/api/quickreplies",
    "/api/meta-campaigns",
]


def _key():
    k = os.environ.get("LOGICHAT_LICENSE_KEY")
    if not k:
        path = os.path.expanduser("~/.logichat_key")
        if os.path.exists(path):
            with open(path) as f:
                k = f.read().strip()
    if not k:
        sys.exit("Falta la clave: define LOGICHAT_LICENSE_KEY o crea ~/.logichat_key")
    return k


_LISTA = {"ts": 0.0, "unread": {}}


# La lista completa pesa ~4,5 MB (5.000+ chats) y tarda ~4 s: antes se bajaba antes de CADA chat abierto
# (hasta 30 veces por minuto) y cargaba a Logichat (10/12: la app se trababa). Ahora se reutiliza 15 s
# y la ronda siembra la lista que ya bajó.
LISTA_MAX_S = 15


def sembrar(convs):
    """La ronda ya bajó la lista: usarla para el control del punto verde."""
    import time
    if isinstance(convs, list) and convs:
        _LISTA.update(ts=time.time(), unread={c.get("from"): bool(c.get("unread")) for c in convs})


def _sin_leer(tel):
    """¿El chat tiene punto verde AHORA? Lista de conversaciones reciente (máx. LISTA_MAX_S de antigüedad)."""
    import time
    if time.time() - _LISTA["ts"] > LISTA_MAX_S:
        st, convs = _crudo("GET", "/cliente/meta/conversations")
        if isinstance(convs, dict):
            convs = convs.get("conversations") or []
        if st != 200 or not isinstance(convs, list):
            return True   # sin lista no hay certeza: no se abre
        _LISTA.update(ts=time.time(), unread={c.get("from"): bool(c.get("unread")) for c in convs})
    return _LISTA["unread"].get(tel, False)


def request(method, path, body=None):
    """Igual que _crudo, pero NUNCA abre un chat con punto verde (regla del dueño 06/12): abrir los mensajes
    lo marca como leído en Logichat. Si el chat está sin leer, devuelve 423 sin tocarlo."""
    if method == "GET" and path.startswith("/cliente/meta/messages/"):
        tel = path.rsplit("/", 1)[-1].split("?")[0]
        if _sin_leer(tel):
            return 423, {"error": "sin leer: no se abre (punto verde de la asesora)"}
    return _crudo(method, path, body)


def _crudo(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        method=method,
        headers={"x-license-key": _key(), "Content-Type": "application/json"},
    )
    for intento in range(5):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                txt = r.read().decode()
                return r.status, (json.loads(txt) if txt.strip().startswith(("{", "[")) else txt)
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()[:500]
        except urllib.error.URLError as e:
            # Fallo al conectar: el pedido no llegó al servidor, es seguro reintentar.
            # Un corte a mitad de respuesta en un POST/PUT/PATCH no se reintenta (podría duplicar).
            conecto = isinstance(e.reason, (ConnectionRefusedError, TimeoutError, OSError)) and "timed out" in str(e.reason).lower()
            if intento == 4 or (method != "GET" and not conecto):
                raise
            import time
            time.sleep(3 * (intento + 1))


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "check":
        st, res = request("GET", "/api/stages")
        print("OK" if st == 200 else "FALLO", st, str(res)[:300])
    elif cmd == "get":
        st, res = request("GET", sys.argv[2])
        print(st)
        print(json.dumps(res, ensure_ascii=False, indent=2) if not isinstance(res, str) else res)
    elif cmd == "resumen":
        for ep in READ_ENDPOINTS:
            st, res = request("GET", ep)
            n = len(res) if isinstance(res, list) else "-"
            print(f"\n=== {ep}  [{st}]  items={n}")
            print(json.dumps(res, ensure_ascii=False, indent=1)[:1500] if not isinstance(res, str) else res)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()


def es_whatsapp(tel):
    """Número normal (573…) o cliente de WhatsApp con nombre de usuario, que Meta muestra como «CO.1234…»."""
    import re
    return bool(re.fullmatch(r"\d{8,15}|[A-Z]{2}\.\d{6,}", tel or ""))
