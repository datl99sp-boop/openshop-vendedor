#!/usr/bin/env python3
"""Aprender de las asesoras (pedido del dueño 24/12): cuando ellas contestan a mano o con el robot apagado,
qué preguntó el cliente, qué respondió la asesora y si eso funcionó.

  python3 aprender_asesoras.py --archivo estado/dia.json --informe estado/asesoras.md

La asesora se reconoce por `sentBy`: los envíos automáticos no lo traen. No abre chats (usa la descarga hecha).
El informe queda en estado/ (no se sube) y no lleva teléfonos completos.
"""
import argparse
import json
import re
import time
from collections import defaultdict

TIPOS = [
    ("genérica: «¿deseas realizar el pedido?»", r"(deseas|quieres|realizar[aá]s).{0,14}(reali\w*).{0,12}pedido"),
    ("agotado y ofrece cambio", r"(agot|no (te )?(la|las|esta|estan|tengo).{0,25}dispon|no la tengo).*(cambi|otra|otro|las demas|parecid|simil|te la tengo)"),
    ("agotado y nada más", r"agot|no.{0,30}dispon|no manej"),
    ("confirma disponible", r"(est[aá]n?|tengo).{0,14}dis?p|^\s*disponible"),
    ("pide datos", r"nombre completo"),
    ("pregunta talla", r"que talla"),
    ("manda catálogo", r"drive\.google"),
    ("guía / estado del pedido", r"\bgu[ií]a\b|transportadora|oficina"),
]
RE_DIR = re.compile(r"\b(calle|cll|cra|carrera|kr|barrio|cl|mz|manzana|transversal|vereda|oficina)\b", re.I)


RE_CIERRE = re.compile(r"^\W*((ok(ey)?|vale|listo|dale|bueno|perfecto|entiendo|muy|muchas|mil|gracias|si|s[ií]|señora?|amable|"
                       r"bien|est[aá]|ya me lleg[oó]|de acuerdo|\[sticker\])\W*)+$", re.I)


def texto(m):
    t = m.get("text") or m.get("transcription") or f"[{m.get('type')}]"
    return re.sub(r"\s+", " ", re.sub(r"\d{6,}", "<num>", t)).strip()


def cliente(m):
    return not m.get("fromMe") and not m.get("fromAI")


def turnos(msgs, desde):
    """(preguntas del cliente, respuesta de la asesora, lo que siguió) por cada vez que ella escribió."""
    ms = sorted((m for m in msgs if m.get("type") not in ("system", "reaction")), key=lambda m: m.get("ts") or 0)
    i = 0
    while i < len(ms):
        if not (ms[i].get("sentBy") and (ms[i].get("ts") or 0) >= desde):
            i += 1
            continue
        j = i
        while j < len(ms) and ms[j].get("sentBy"):
            j += 1
        antes = [m for m in ms[max(0, i - 6):i] if cliente(m)][-2:]
        yield antes, ms[i:j], ms[j:]
        i = j


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--archivo", default="estado/dia.json")
    p.add_argument("--informe", default="estado/asesoras.md")
    a = p.parse_args()
    d = json.load(open(a.archivo))
    desde, crm = d.get("desde") or 0, d.get("crm") or {}
    cuenta, pares, sin_resp, esperas = defaultdict(lambda: [0, 0, 0]), [], [], []
    chats = apagado = 0
    ahora = time.time() * 1000
    for tel, msgs in d["msgs"].items():
        ts = list(turnos(msgs, desde))
        off = bool((crm.get(tel) or {}).get("iaDisabled"))
        if ts:
            chats += 1
            apagado += off
        for antes, resp, sigue in ts:
            r = " / ".join(texto(m)[:160] for m in resp)
            tipo = next((n for n, rx in TIPOS if re.search(rx, r, re.I)), "otra")
            fin = (resp[-1].get("ts") or 0) + 86400_000
            post = [m for m in sigue if cliente(m) and (m.get("ts") or 0) < fin]
            c = cuenta[tipo]
            c[0] += 1
            c[1] += bool(post)
            c[2] += any(RE_DIR.search(texto(m)) and re.search(r"\d", texto(m)) for m in post)
            if antes:
                esperas.append(((resp[0].get("ts") or 0) - (antes[-1].get("ts") or 0)) / 60000)
                pares.append(f"- …{tel[-4:]}{' (robot apagado)' if off else ''} [{tipo}]\n  C: {' / '.join(texto(m)[:130] for m in antes)}\n"
                             f"  A: {r[:420]}\n  → {texto(post[0])[:90] if post else '(silencio)'}")
        ult = [m for m in msgs if m.get("type") not in ("system", "reaction")]
        ult = max(ult, key=lambda m: m.get("ts") or 0) if ult else None
        if ult and cliente(ult) and not RE_CIERRE.search(texto(ult)) and (off or ts) and ahora - (ult.get("ts") or 0) > 3600_000:
            sin_resp.append(f"- …{tel[-4:]} desde {time.strftime('%d/%m %H:%M', time.localtime(ult['ts'] / 1000))}: {texto(ult)[:140]}")
    esperas.sort()
    med = f"{esperas[len(esperas) // 2]:.0f} min" if esperas else "sin datos"
    out = [f"# Lo que respondieron las asesoras\n{chats} chats ({apagado} con el robot apagado) · espera mediana {med}\n",
           "## Qué funciona (en 24 h: contestó / mandó dirección)"]
    for t, (n, c, dr) in sorted(cuenta.items(), key=lambda x: -x[1][0]):
        out.append(f"- {t}: {n} veces · contestó {c * 100 // n}% · mandó dirección {dr * 100 // n}%")
    out += [f"\n## Clientes esperando a la asesora hace más de 1 h ({len(sin_resp)})", *sin_resp,
            f"\n## Pregunta → respuesta de la asesora ({len(pares)})", *pares]
    open(a.informe, "w").write("\n".join(out) + "\n")
    print("\n".join(out[: 3 + len(cuenta)]))
    print(f"Esperando a la asesora: {len(sin_resp)} · informe: {a.informe}")


if __name__ == "__main__":
    main()
