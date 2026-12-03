#!/usr/bin/env python3
"""Autorrevisión del vendedor: analiza los chats de un período y encuentra
  1) errores del bot (los que el dueño ya corrigió y otros), con ejemplos,
  2) el embudo de venta (catálogo → talla → fotos → cotización → datos → pedido registrado),
  3) ventas calientes que no se cerraron (para retomarlas).

  python3 autorrevision.py --archivo hoy.json             (usa una descarga ya hecha)
  python3 autorrevision.py --horas 24 --informe informe.md (descarga y escribe el informe)
No imprime teléfonos completos ni nombres.
"""
import argparse
import os
import json
import re
import time
from collections import Counter, defaultdict

RE_PRECIO = re.compile(r"\$\s?\d{2,3}[.,]\d{3}")
RE_DATOS = re.compile(r"(calle|carrera|cra|cll|kr|barrio|#\s*\d|manzana|mz|apto|c\.?c\.?\s*\d|c[eé]dula)", re.I)
RE_REGISTRADO = re.compile(r"qued[oó] registrad", re.I)
RE_TALLA = re.compile(r"\b(talla\s*)?(s|m|l|xl|xxl|2xl|30|32|34|36|38)\b", re.I)

ERRORES = {
    "saludo_repetido": "Volvió a saludar / «¿En qué podemos ayudarte?» en un chat ya abierto",
    "marca_mal_escrita": "Escribió «OpenShop» en el saludo",
    "pide_hashtag": "Le pidió al cliente escribir un hashtag",
    "lista_disenos_falsa": "Escribió una lista «Diseño 1, 2, 3…» sin fotos",
    "fotos_inventadas": "Dijo «ya tengo tus fotos» sin que el cliente enviara imágenes",
    "producto_equivocado": "El cliente tuvo que corregir el producto (camisetas/pantalonetas)",
    "niega_marca": "Dijo que no tenemos una marca en vez de mandar la carpeta de su talla",
    "foto_sin_cotizar": "El cliente mandó fotos y nadie le cotizó en 10 minutos",
    "cliente_sin_respuesta": "El cliente escribió y nadie le respondió en 10 minutos",
    "mensaje_sin_pregunta": "Respuesta del bot que no termina con pregunta ni siguiente paso",
    "repite_cuantas": "Preguntó «¿cuántas?» más de una vez",
    "talla_no_manejada_mal": "Pidieron 3XL/4XL y no ofreció la talla más cercana",
}


def texto(m):
    return (m.get("text") or m.get("transcription") or "").strip()


def es_bot(m):
    return bool(m.get("fromAI"))


def saliente(m):
    return bool(m.get("fromAI") or m.get("fromMe"))


def analizar_chat(msgs, desde):
    errores = []
    nuevos = [m for m in msgs if (m.get("ts") or 0) >= desde]
    if not nuevos:
        return errores, {}
    hubo_antes = False
    cuantas = 0
    for i, m in enumerate(msgs):
        t = texto(m)
        reciente = (m.get("ts") or 0) >= desde
        if es_bot(m) and reciente:
            tl = t.lower()
            if ("bienvenido" in tl or "en qué podemos ayudarte" in tl) and hubo_antes:
                errores.append(("saludo_repetido", t))
            if "bienvenido a openshop" in tl:
                errores.append(("marca_mal_escrita", t))
            if re.search(r"#\w{4,}", t):
                errores.append(("pide_hashtag", t))
            if len(re.findall(r"dise[ñn]o \d", tl)) >= 3:
                errores.append(("lista_disenos_falsa", t))
            if re.search(r"ya tengo tus fotos|ya tengo tu selecci", tl):
                previas = [x for x in msgs[:i] if x.get("type") == "image" and not saliente(x)]
                if not previas:
                    errores.append(("fotos_inventadas", t))
            if re.search(r"no (contamos|manejamos|tenemos) (con )?(referencias|la marca|esa marca|marcas)", tl):
                errores.append(("niega_marca", t))
            if re.search(r"¿?cu[aá]ntas (prendas|camisetas|pantalonetas|fueron|elegiste|quieres)", tl):
                cuantas += 1
                if cuantas == 2:
                    errores.append(("repite_cuantas", t))
            if t and "?" not in t and not RE_REGISTRADO.search(t) and len(t) > 25:
                errores.append(("mensaje_sin_pregunta", t))
        if not saliente(m) and reciente:
            tl = t.lower()
            if re.search(r"(busco|quiero|era|son|necesito) (camisetas|camisas|pantalonetas)[,.]? no", tl) or \
               re.search(r"no (pantalonetas|camisetas)", tl):
                errores.append(("producto_equivocado", t))
            if re.search(r"\b(3xl|xxxl|4xl|5xl)\b", tl):
                resp = next((texto(x) for x in msgs[i + 1:] if es_bot(x)), "")
                if "xxl" not in resp.lower():
                    errores.append(("talla_no_manejada_mal", t))
            # sin respuesta en 10 min (texto del cliente)
            if m.get("type") in (None, "text", "chat", "audio") and t:
                sig = next((x for x in msgs[i + 1:] if saliente(x)), None)
                if (sig is None and time.time() * 1000 - (m.get("ts") or 0) > 600_000) or \
                   (sig and (sig.get("ts") or 0) - (m.get("ts") or 0) > 600_000):
                    errores.append(("cliente_sin_respuesta", t))
        if saliente(m) or not reciente:
            hubo_antes = hubo_antes or bool(t) or m.get("type") == "image"
        else:
            hubo_antes = True
    # fotos sin cotizar
    fotos = [m for m in nuevos if m.get("type") == "image" and not saliente(m)]
    if fotos:
        ult = fotos[-1]
        cot = [x for x in msgs if saliente(x) and (x.get("ts") or 0) > (ult.get("ts") or 0)
               and (x.get("ts") or 0) - (ult.get("ts") or 0) < 600_000 and RE_PRECIO.search(texto(x))
               and "¿cuánt" not in texto(x).lower()]
        if not cot and time.time() * 1000 - (ult.get("ts") or 0) > 600_000:
            errores.append(("foto_sin_cotizar", f"{len(fotos)} foto(s)"))
    # embudo
    todo_out = " ".join(texto(x) for x in msgs if saliente(x))
    todo_cli = " ".join(texto(x) for x in msgs if not saliente(x))
    etapa = {
        "catalogo": "drive.google.com" in todo_out,
        "talla": bool(RE_TALLA.search(todo_cli)),
        "fotos": any(x.get("type") == "image" and not saliente(x) for x in msgs),
        # Cotizado = un total real; el mensaje del catálogo («3 por $159.900, te quedan en…») no cuenta.
        "cotizado": any(re.search(r"(te queda|te quedan|quedan en el combo)[^\n]*\$", texto(x), re.I)
                        and "drive.google.com" not in texto(x) for x in msgs if saliente(x)),
        "datos": bool(RE_DATOS.search(todo_cli)),
        "registrado": bool(RE_REGISTRADO.search(todo_out)),
    }
    return errores, etapa


def calientes(data, horas_max=48):
    """Chats con fotos, cotización o datos, sin pedido registrado ni etapa de venta, activos en las últimas horas."""
    vendidas = {"GestionarPedido", "Pagado", "Despacho", "Transito", "Entregado", "Liquidado", "Perdido"}
    out = []
    ahora = time.time() * 1000
    for tel, msgs in data["msgs"].items():
        conv, crm = data["convs"].get(tel, {}), data["crm"].get(tel, {})
        if (conv.get("stageName") or crm.get("stageName")) in vendidas or crm.get("iaDisabled") or crm.get("advisorId"):
            continue
        _, e = analizar_chat(msgs, 0)
        if e.get("registrado") or not (e.get("fotos") or e.get("cotizado") or e.get("datos")):
            continue
        ult_cli = max((m.get("ts") or 0 for m in msgs if not saliente(m)), default=0)
        horas = (ahora - ult_cli) / 3.6e6
        if horas > horas_max:
            continue
        nivel = 3 if e.get("datos") else 2 if e.get("cotizado") else 1
        out.append({"tel": tel, "horas_desde_cliente": round(horas, 1), "nivel": nivel, **e,
                    "valor": crm.get("dealValue") or 0})
    return sorted(out, key=lambda x: (-x["nivel"], x["horas_desde_cliente"]))


def informe(data, desde):
    cont, ejemplos, embudo = Counter(), defaultdict(list), Counter()
    for tel, msgs in data["msgs"].items():
        errs, et = analizar_chat(msgs, desde)
        for k, v in et.items():
            embudo[k] += v
        embudo["chats"] += 1 if et else 0
        for k, ej in set(errs):
            cont[k] += 1
            if len(ejemplos[k]) < 3:
                ejemplos[k].append(ej.replace("\n", " ")[:160])
    return cont, ejemplos, embudo


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--archivo")
    p.add_argument("--desde", help="AAAA-MM-DD HH:MM (hora local)")
    p.add_argument("--informe")
    a = p.parse_args()
    data = json.load(open(a.archivo))
    desde = time.mktime(time.strptime(a.desde, "%Y-%m-%d %H:%M")) * 1000 if a.desde else 0
    cont, ejemplos, embudo = informe(data, desde)
    hot = calientes(data)
    lineas = ["# Autorrevisión del vendedor", "", "## Embudo"]
    for k in ["chats", "catalogo", "talla", "fotos", "cotizado", "datos", "registrado"]:
        lineas.append(f"- {k}: {embudo[k]}")
    lineas += ["", "## Errores del bot (chats afectados)"]
    for k, n in cont.most_common():
        lineas.append(f"- **{ERRORES[k]}**: {n}")
        for ej in ejemplos[k]:
            lineas.append(f"    - «{ej}»")
    lineas += ["", f"## Ventas calientes sin cerrar: {len(hot)}"]
    for h in hot[:40]:
        lineas.append(f"- …{h['tel'][-4:]} · nivel {h['nivel']} · hace {h['horas_desde_cliente']} h · "
                      f"fotos {h['fotos']} · cotizado {h['cotizado']} · datos {h['datos']} · ${h['valor']:,}")
    txt = "\n".join(lineas)
    if a.informe:
        open(a.informe, "w").write(txt)
    print(txt)
    os.makedirs("estado", exist_ok=True)
    json.dump(hot, open(os.path.join("estado", "calientes.json"), "w"))   # carpeta ignorada por git


if __name__ == "__main__":
    main()
