#!/usr/bin/env python3
"""Vendedor OpenShop — versión GRATIS (sin IA, $0).

Lee cada chat con reglas fijas:
  * reconoce qué catálogo de Drive envió el robot → producto y talla,
  * cuenta las fotos que el cliente mandó después del catálogo (o usa la cantidad que escribió),
  * cotiza con la tabla de precios vigente,
  * detecta dirección, teléfono, medio de pago y comprobante,
  * mueve la etapa (Conversaciones → Lead → Pedido → GestionarPedido), pone etiquetas,
    asigna asesor cuando el pedido está listo y deja una nota para el asesor.
No describe los diseños de las fotos (eso requiere IA). Nunca le escribe a un cliente.

  python3 vendedor_gratis.py --horas 24 --max 30                 # modo prueba: solo informe
  python3 vendedor_gratis.py --modo sombra --vigilar 120         # actualiza el CRM cada 2 min
"""
import argparse
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

import logichat
from crm import aplicar, decidir_cambios
import cotizador
import promos
import despacho
import vitrina
import ventas_meta
import ventas_datos
import revision
import postventa
import alertas
import datos_pendientes
import catalogo
import revisar_precio
import precios_fijos
import robot_vivo
import seguimiento

AQUI = os.path.dirname(os.path.abspath(__file__))
ESTADO = os.environ.get("VENDEDOR_ESTADO", os.path.join(AQUI, "estado", "vendedor-estado.json"))
INFORMES = os.path.join(AQUI, "informes")
# En servidores con registros públicos (GitHub Actions) no se imprimen nombres ni teléfonos.
SILENCIOSO = os.environ.get("VENDEDOR_SILENCIOSO") == "1"

CATALOGOS = {
    "1176RBml-iZ8YWebqljY6ZEgiHbsrBlX8": ("camisetas", ""),
    "1ZLjxdOJeHWhV7LaFEFw0MbyH1s5yOUhI": ("camisetas", ""),   # catálogo general del mensaje oficial de camisetas
    "1g1z4k37fLXJxi3HvHi-gk_B1wHfr57vg": ("camisetas", "M"),
    "1S2S-zyLIFFT_CCmRWhdCmKeJHLcvEcuM": ("camisetas", "L"),
    "1nbo0TxS901J_hhcUSfv1NsjFVk8Av76J": ("camisetas", "XL"),
    "14Bu-8kSMfrr5_9bvDZ99x5Z6UE0LoW5U": ("camisetas", "XXL"),
    "1NRKi64OJZX-moYbtIEI-VIxilm6RSSy2": ("pantalonetas", ""),
    "1PaGWd3_ItyniA_hr38SDg1Z4hBUXUKiI": ("pantalonetas", "S"),
    "1XYC4aJmNrKvqHePHqH6heakL_EgIWOE4": ("pantalonetas", "M"),
    "1RuLYT9kfvxl6qjN9IrctYYvkxPacbSR4": ("pantalonetas", "L"),
    "1V7KNOow3m529rQYY9G1aSBvGaoCkL5Qv": ("pantalonetas", "XL"),
    "1PYwd59F71Nzxo0ng5ogP71eFBvmtVsas": ("pantalonetas", "XXL"),
}
PRECIOS = {
    "camisetas": {1: 109900, 2: 159900, 3: 199900, 4: 249900, 5: 289900, 6: 339900},
    "pantalonetas": {1: 99900, 2: 139900, 3: 179900, 4: 219900, 5: 259900, 6: 299900},
}
precios_fijos.verificar(("vendedor PRECIOS camisetas", PRECIOS["camisetas"], "cam"),
                       ("vendedor PRECIOS pantalonetas", PRECIOS["pantalonetas"], "pan"),
                       ("promos camisetas", promos.PRECIOS["camisetas"], "cam"),
                       ("promos pantalonetas", promos.PRECIOS["pantalonetas"], "pan"))
assert cotizador.COMBO3 == {"camisetas": precios_fijos.CAMISETAS[3], "pantalonetas": precios_fijos.PANTALONETAS[3]}, \
    "PRECIOS BLINDADOS: combo de 3 del cotizador no coincide"
NUMEROS = {"una": 1, "uno": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
           "ocho": 8, "nueve": 9, "diez": 10, "docena": 12, "media docena": 6}
RE_DIRECCION = re.compile(r"\b(calle|cll|cl|carrera|cra|kr|kra|diagonal|dg|transversal|tv|avenida|av|"
                          r"barrio|apto|apartamento|manzana|mz|torre|vereda)\b|#\s*\d", re.I)
RE_PREGUNTA_PRECIO = re.compile(r"\?|cu[aá]nto|precio|valen?\b|vale[n]? |cuesta|si (pido|llevo|compro|cojo)|"
                                r"qu[eé] (precio|valor)|a c[oó]mo|acomo", re.I)
RE_COMPRA_FIRME = re.compile(r"\b(quiero|me llevo|me las llevo|p[ií]deme|sep[aá]r|ap[aá]rt|m[aá]nd(amelas|ame)|"
                             r"d[ée]me|dame|necesito)\b(?<!si pido)", re.I)
RE_TELEFONO = re.compile(r"\b3\d{9}\b")
RE_PAGO = [("transferencia", re.compile(r"transfer|nequi|daviplata|bancolombia", re.I)),
           ("contraentrega", re.compile(r"contra ?entrega|al recibir|cuando llegue|pago en casa", re.I)),
           ("Addi", re.compile(r"\baddi\b", re.I)), ("Sistecrédito", re.compile(r"sistecr", re.I)),
           ("link de pago", re.compile(r"link de pago", re.I))]
RE_COMPROBANTE = re.compile(r"comprobante|ya (pagu|transfer|consign)|ya te (pagu|transfer)", re.I)
RE_PERDIDO = re.compile(r"no me interesa|ya no (quiero|lo quiero|las quiero)|no gracias|ya compr[eé] en otro", re.I)
RE_INTERES = re.compile(r"cat[aá]logo|precio|cu[aá]nto|valen|tallas?|dise[ñn]os|quiero|me interesa|env[ií]o", re.I)
RE_LISTO_BOT = re.compile(r"qued[oó] registrad[ao]|revisar disponibilidad en bodega|pasamos a bodega", re.I)
RE_COTIZADO = re.compile(r"(te queda|te quedan|quedan en el combo|te salen)[^\n]{0,60}\$\s?\d", re.I)
RE_CEDULA = re.compile(r"\b(c\.?\s?c\.?|c[eé]dula|cc)\s*[:#]?\s*([\d.]{6,13})|\b(\d{1,3}\.\d{3}\.\d{3})\b", re.I)


def cantidad_escrita(texto):
    """Cantidad solo si el cliente la dice claramente: '3 camisetas', 'quiero 4', 'dame las tres', 'media docena'."""
    t = texto.lower()
    num = r"(\d{1,2}|una|uno|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez|docena|media docena)"
    patrones = [
        rf"\b{num}\s+(camis\w*|pantal\w*|prendas?|unidades?|de esas|de estas)",
        rf"\b(quiero|llevo|llevar[ií]a|dame|serian|ser[ií]an|son|las|me llevo|pido)\s+(las\s+)?{num}\b",
    ]
    if re.search(r"\bmedia docena\b", t):
        return 6
    if re.search(r"\bdocenas?\b", t):
        return 12
    for pat in patrones:
        for m in re.finditer(pat, t):
            v = next(g for g in m.groups() if g and re.fullmatch(num, g))
            n = NUMEROS.get(v) or (int(v) if v.isdigit() else 0)
            if 1 <= n <= 60 and n not in (30, 32, 34, 36, 38):
                return n
    return 0


def normalizar(msgs):
    """Letras decorativas («𝕄𝕒𝕟𝕕𝕖 𝕗𝕠𝕥𝕠𝕤», 𝐋𝐞𝐭𝐫𝐚𝐬 𝐧𝐞𝐠𝐫𝐢𝐭𝐚𝐬…) → texto normal, para que las reglas las entiendan
    (caso 04/12: el cliente pidió fotos con esas letras y no se le mandaron)."""
    import unicodedata
    if not isinstance(msgs, list):
        return msgs
    for m in msgs:
        for k in ("text", "transcription"):
            if isinstance(m.get(k), str) and not m[k].isascii():
                m[k] = unicodedata.normalize("NFKC", m[k])
    return msgs


def analizar(contacto, mensajes):
    producto, talla, i_catalogo = "", "", -1
    for i, m in enumerate(mensajes):
        if m.get("fromAI") or m.get("fromMe"):
            for fid in re.findall(r"folders/([\w-]+)", m.get("text") or ""):
                if fid in CATALOGOS:
                    producto, t = CATALOGOS[fid]
                    talla = t or talla
                    i_catalogo = i
    titular = ((contacto.get("ctwaData") or {}).get("headline") or "").lower()
    textos_cliente = [(m.get("text") or m.get("transcription") or "") for m in mensajes
                      if not m.get("fromAI") and not m.get("fromMe")]
    todo_cliente = " ".join(textos_cliente)
    if not producto:
        bajo = (todo_cliente + " " + titular).lower()
        producto = ("pantalonetas" if "pantalonet" in bajo else "camisetas" if "camiset" in bajo else "")

    despues = mensajes[i_catalogo + 1:] if i_catalogo >= 0 else []
    fotos = sum(1 for m in despues if m.get("type") == "image" and not m.get("fromAI") and not m.get("fromMe"))
    # 12/12 (…8910): «¿si pido 3 en qué precio quedan?» es una pregunta de precio, no una selección. Contarla
    # pasaba el chat a «Pedido» y salía el recordatorio «solo me faltan tus datos» sin haber escogido nada.
    texto_despues = " ".join(t for t in ((m.get("text") or m.get("transcription") or "") for m in despues
                                         if not m.get("fromAI") and not m.get("fromMe"))
                             if not RE_PREGUNTA_PRECIO.search(t) or RE_COMPRA_FIRME.search(t))
    escrita = cantidad_escrita(texto_despues)
    cantidad = fotos if (fotos and escrita > fotos * 2 and escrita < 12) else (escrita or fotos)
    total = promos.precio_total(cantidad if producto == "camisetas" else 0,
                                cantidad if producto == "pantalonetas" else 0) if producto and cantidad else 0

    direccion = next((t for t in textos_cliente if RE_DIRECCION.search(t) and re.search(r"\d", t)), "")
    telefono = next(iter(RE_TELEFONO.findall(todo_cliente)), "")
    cedula = bool(RE_CEDULA.search(todo_cliente))
    pago = next((n for n, r in RE_PAGO if r.search(todo_cliente)), "")
    comprobante = bool(RE_COMPROBANTE.search(todo_cliente))
    bot_listo = any(m.get("fromAI") and RE_LISTO_BOT.search(m.get("text") or "") for m in despues)
    cotizado = any((m.get("fromAI") or m.get("fromMe")) and RE_COTIZADO.search(m.get("text") or "") for m in despues)

    if RE_PERDIDO.search(" ".join(textos_cliente[-3:])):
        etapa = "Perdido"
    elif comprobante or bot_listo and cantidad or (cantidad and direccion and pago):
        etapa = "GestionarPedido"
    elif cantidad:
        etapa = "Pedido"
    elif i_catalogo >= 0 or RE_INTERES.search(todo_cliente + " " + titular):
        etapa = "Lead"
    else:
        etapa = "Conversaciones"

    faltan = [n for n, v in (("cantidad", cantidad), ("talla", talla), ("dirección", direccion),
                             ("teléfono", telefono), ("cédula (obligatoria si va a oficina)", cedula or direccion), ("medio de pago", pago)) if not v]
    if cantidad >= promos.MAYOR_DESDE:
        faltan.append("pedido por mayor: confirmar cantidades por talla")
    precio_txt = f"${total:,}".replace(",", ".") if total else "por cotizar"
    resumen = (f"{'Interesado en ' + producto if producto else 'Producto sin definir'}"
               f"{' talla ' + talla if talla else ''}. "
               + (f"Envió {fotos} foto(s) después del catálogo. " if fotos else "")
               + (f"Pide {cantidad} → {precio_txt}. " if cantidad else "")
               + (f"Dirección: {direccion[:120]}. " if direccion else "")
               + (f"Pago: {pago}. " if pago else "")
               + ("⚠ Dice que ya pagó: revisar comprobante. " if comprobante else ""))
    siguiente = {
        "Conversaciones": "Enviar catálogo y preguntar talla.",
        "Lead": "Que elija diseños: pedir fotos de los que le gustan.",
        "Pedido": "Confirmar selección y pedir datos de envío y medio de pago.",
        "GestionarPedido": "Validar disponibilidad en bodega, confirmar al cliente y despachar.",
        "Perdido": "Cliente no interesado. Opcional: retomar con plantilla en unos días.",
    }[etapa]
    return {
        "producto": producto or "desconocido", "etapa": etapa, "motivo_etapa": "reglas",
        "fotos_de_prendas": fotos, "descripcion_fotos": [], "comprobante_de_pago": comprobante,
        "cantidad_prendas": cantidad, "talla": talla, "total_cotizado": total, "modalidad_pago": pago,
        "nombre": "", "telefono": telefono, "direccion": direccion[:200], "ciudad": "",
        "datos_faltantes": faltan, "necesita_asesor_ahora": etapa == "GestionarPedido",
        "errores_del_bot": [], "resumen_para_asesor": resumen.strip(), "siguiente_paso": siguiente,
    }


def ronda(args, estado):
    _, etapas = logichat.request("GET", "/api/stages")
    _, asesores = logichat.request("GET", "/api/advisors")
    _, etiquetas = logichat.request("GET", "/api/labels")
    _, data = logichat.request("GET", "/cliente/data")
    crm = data.get("crm_contacts", {}) if isinstance(data, dict) else {}
    _, convs = logichat.request("GET", "/cliente/meta/conversations")
    logichat.sembrar(convs)
    convs = [c for c in (convs if isinstance(convs, list) else []) if c.get("from")]
    ahora = time.time() * 1000
    if args.chat:
        candidatos = [c for c in convs if c["from"] == args.chat] or [{"from": args.chat}]
    else:
        candidatos = sorted(
            (c for c in convs
             if (c.get("lastTs") or 0) > max(estado.get(c["from"], 0), ahora - args.horas * 3600e3)
             and ahora - (c.get("lastTs") or 0) > args.silencio * 60e3
             and not c.get("unread")),   # abrirlo le quitaría el «no leído» al asesor
            key=lambda c: c.get("lastTs") or 0, reverse=True)[: args.max]
    os.makedirs(INFORMES, exist_ok=True)
    salida = os.path.join(INFORMES, f"gratis-{datetime.now():%Y-%m-%d}.jsonl")
    print(f"{datetime.now():%H:%M:%S} · {len(candidatos)} chats · modo {args.modo} · sin IA ($0)"
          + (f" · fotos en chats sin leer: {'APAGADAS' if estado.get('vitsl:off') else 'activas'}" if args.vitrina else ""))
    for conv in candidatos:
        tel = conv["from"]
        contacto = {**conv, **crm.get(tel, {})}
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
        msgs = normalizar(msgs)
        if st != 200 or not isinstance(msgs, list) or not msgs:
            continue
        a = analizar(contacto, msgs)
        cambios = decidir_cambios(contacto, a, etapas, asesores, etiquetas)
        if not a["descripcion_fotos"] and INICIO_IA_PRESENTE(contacto):
            cambios.pop("nota", None)  # no pisar una nota más completa hecha con IA
        aplicado = None
        if args.modo == "sombra":
            aplicado = aplicar(tel, contacto, cambios)[0] if "nota" in cambios else aplicar_sin_nota(tel, cambios)
        if args.modo == "sombra" and tel != despacho.BODEGA:
            revision.actualizar(tel, contacto, msgs, estado)
        estado[tel] = conv.get("lastTs") or ahora
        if not SILENCIOSO:
          with open(salida, "a") as f:
            f.write(json.dumps({"telefono": tel, "nombre": contacto.get("name") or conv.get("pushName"),
                                "etapa_antes": contacto.get("stageName") or "", "analisis": a,
                                "mueve_a": (cambios.get("stage") or {}).get("name"), "aplicado": aplicado,
                                "ts": datetime.now().isoformat(timespec="seconds")}, ensure_ascii=False) + "\n")
        quien = "chat" if SILENCIOSO else f"{tel} {contacto.get('name') or ''}"
        print(f" ✓ {quien}: {contacto.get('stageName') or '—'} → "
              f"{(cambios.get('stage') or {}).get('name') or '(igual)'} · {a['cantidad_prendas']} {a['producto']} "
              f"{a['talla']} · ${a['total_cotizado']:,}")
        if args.modo == "sombra":
            guardar_estado(estado)
    return salida


def INICIO_IA_PRESENTE(contacto):
    notas = contacto.get("notes") or ""
    return "Fotos elegidas:" in notas  # nota previa hecha con IA (describe diseños)


def aplicar_sin_nota(tel, cambios):
    campos = {"updatedAt": int(time.time() * 1000)}
    if "stage" in cambios:
        campos.update(stageId=cambios["stage"]["id"], stageName=cambios["stage"]["name"])
    if "advisor" in cambios:
        campos.update(advisorId=cambios["advisor"]["id"], advisorName=cambios["advisor"]["name"])
    if "dealValue" in cambios:
        campos["dealValue"] = cambios["dealValue"]
    if "labels" in cambios:
        campos["labels"] = cambios["labels"]
    if len(campos) == 1:
        return "sin cambios"
    return logichat.request("PATCH", f"/api/contacts/{tel}", campos)[0]


_ETIQUETA_REVISAR = {}


def marcar_por_revisar(tel, contacto):
    """Logichat marca el chat como leído al abrirlo por la API y no permite desmarcarlo:
    se le pone la etiqueta «👀 Por revisar» para que el asesor lo encuentre y la quite al revisarlo."""
    if not _ETIQUETA_REVISAR:
        _, labels = logichat.request("GET", "/api/labels")
        lab = next((l for l in (labels or []) if "Por revisar" in l.get("name", "")), None)
        if not lab:
            return
        _ETIQUETA_REVISAR.update(lab)
    labs = list(contacto.get("labels") or [])
    if _ETIQUETA_REVISAR["id"] in labs:
        return
    labs.append(_ETIQUETA_REVISAR["id"])
    logichat.request("PATCH", f"/api/contacts/{tel}", {"labels": labs, "updatedAt": int(time.time() * 1000)})
    contacto["labels"] = labs


RE_VIDEO = re.compile(r"\bv[ií]deos?\b|videollamad|video ?llamad", re.I)


def avisar_video(tel, contacto, msgs, estado, enviar=True):
    """El cliente pidió video o videollamada de las prendas (regla del dueño: siempre sí). Como lo hace una
    persona, se deja nota y la etiqueta «👀 Por revisar» para que el asesor grabe el video o la programe."""
    ya = estado.get("video:" + tel, 0)
    pide = [m for m in msgs if not (m.get("fromAI") or m.get("fromMe")) and (m.get("ts") or 0) > ya
            and time.time() - (m.get("ts") or 0) / 1000 < 6 * 3600
            and RE_VIDEO.search(m.get("text") or m.get("transcription") or "")]
    if not pide:
        return False
    estado["video:" + tel] = pide[-1].get("ts") or 0
    if not enviar:
        return True
    llamada = any(re.search(r"llamad", m.get("text") or m.get("transcription") or "", re.I) for m in pide)
    hora = time.strftime("%d/%m %H:%M", time.localtime((pide[-1].get("ts") or 0) / 1000))
    nota = (f"🎥 PIDIÓ {'VIDEOLLAMADA' if llamada else 'VIDEO'} {hora}: "
            + ("programar la videollamada para mostrarle las prendas en vivo." if llamada
               else "separar sus prendas y grabarle el video de esas mismas."))
    campos = {"notes": (nota + "\n\n" + (contacto.get("notes") or "")).strip(), "updatedAt": int(time.time() * 1000)}
    logichat.request("PATCH", f"/api/contacts/{tel}", campos)
    contacto["notes"] = campos["notes"]
    marcar_por_revisar(tel, contacto)
    return True


RE_PAGO_ELIGE = re.compile(r"transferen|\baddi\b|sistecr|link( de pago)?|\bnequi\b|daviplata|bancolombia|tarjeta|\bpse\b", re.I)
NOMBRE_PAGO = [("transferen|nequi|daviplata|bancolombia|pse", "TRANSFERENCIA (5 % de descuento)"), ("addi", "ADDI"),
               ("sistecr", "SISTECRÉDITO"), ("link|tarjeta", "LINK DE PAGO")]
OPCION_PAGO = {"2": "TRANSFERENCIA (5 % de descuento)", "3": "ADDI O SISTECRÉDITO", "4": "LINK DE PAGO"}


def avisar_pago(tel, contacto, msgs, estado, enviar=True):
    """Cierre: el cliente eligió un medio de pago que necesita a una persona (cuenta, Addi, link). El bot no
    inventa cuentas ni links: se deja nota y «👀 Por revisar» para que el asesor envíe los datos de pago."""
    ya = estado.get("pago:" + tel, 0)
    medio, ts = "", 0
    for i, m in enumerate(msgs):
        if m.get("fromAI") or m.get("fromMe") or (m.get("ts") or 0) <= ya:
            continue
        if time.time() - (m.get("ts") or 0) / 1000 > 6 * 3600:
            continue
        t = (m.get("text") or m.get("transcription") or "").strip()
        previo = next((x for x in reversed(msgs[:i]) if x.get("fromAI") or x.get("fromMe")), {})
        if re.fullmatch(r"[234]\W*", t) and "pagar" in (previo.get("text") or "").lower():
            medio, ts = OPCION_PAGO[t[0]], m.get("ts") or 0
        elif RE_PAGO_ELIGE.search(t) and any("$" in (x.get("text") or "") for x in msgs[:i] if x.get("fromAI") or x.get("fromMe")):
            medio = next(n for r, n in NOMBRE_PAGO if re.search(r, t, re.I))
            ts = m.get("ts") or 0
    if not medio:
        return False
    estado["pago:" + tel] = ts
    if not enviar:
        return True
    hora = time.strftime("%d/%m %H:%M", time.localtime(ts / 1000))
    accion = ("verificar el comprobante en la cuenta antes de despachar." if medio.startswith("TRANSF")
              else "enviarle el link/los datos para pagar y confirmar el pedido.")
    nota = f"💳 ELIGIÓ PAGO POR {medio} {hora}: {accion}"
    campos = {"notes": (nota + "\n\n" + (contacto.get("notes") or "")).strip(), "updatedAt": int(time.time() * 1000)}
    logichat.request("PATCH", f"/api/contacts/{tel}", campos)
    contacto["notes"] = campos["notes"]
    marcar_por_revisar(tel, contacto)
    return True


_POOL_VITRINA = ThreadPoolExecutor(max_workers=2)
_HILOS_VITRINA = []


def _vitrina_fondo(tel, carpetas, prod, talla, estado, quien):
    try:
        enviadas = vitrina.enviar_vitrina(tel, carpetas, prod, talla)
        estado["vitn:" + tel] = {"ts": int(time.time() * 1000), "producto": prod,
                                 "refs": [n for _, _, n in enviadas]}
        print(f"{datetime.now():%H:%M:%S} 🖼️ vitrina: {len(enviadas)} fotos enviadas a {quien}")
    except Exception as e:  # noqa: BLE001
        print(f"{datetime.now():%H:%M:%S} ! vitrina fallida: {type(e).__name__}")


def _vitrina_sin_leer_fondo(tel, carpetas, prod, talla, estado, quien, probar):
    _vitrina_fondo(tel, carpetas, prod, talla, estado, quien)
    if probar:
        sigue = vitrina.sigue_sin_leer(tel)
        estado["vitsl:probado"] = int(time.time())
        if sigue is False:
            estado["vitsl:off"] = True
            print(f"{datetime.now():%H:%M:%S} ⚠️ vitrina sin leer: el envío le quitó el punto verde → función APAGADA")
        else:
            print(f"{datetime.now():%H:%M:%S} 🖼️ vitrina sin leer: el chat sigue sin leer (punto verde intacto)")


def vitrina_sin_leer(convs, estado, args):
    """Fotos pedidas en chats SIN LEER, decididas con las vistas previas (sin abrir el chat)."""
    for c in convs:
        tel = c["from"]
        if not c.get("unread") or tel == despacho.BODEGA or tel in alertas.NUMEROS_ASESORAS or c.get("closed"):
            continue
        pedido = vitrina.evaluar_sin_leer(tel, estado, CATALOGOS)
        if not pedido:
            continue
        carpetas, prod, talla, ts_ped = pedido
        estado["vit:" + tel] = ts_ped
        quien = "chat sin leer" if SILENCIOSO else tel
        if not args.cotizar:
            print(f"{datetime.now():%H:%M:%S} 🖼️ (prueba) enviaría fotos de {prod} {talla} a {quien}")
            continue
        contacto = alertas._contacto(tel) or {}
        if contacto.get("iaDisabled"):
            continue   # la asesora tiene el chat
        estado["vitn:" + tel] = {"ts": int(time.time() * 1000), "producto": prod, "refs": []}
        probar = not estado.get("vitsl:probado")
        _HILOS_VITRINA.append(_POOL_VITRINA.submit(_vitrina_sin_leer_fondo, tel, carpetas, prod, talla,
                                                   estado, quien, probar))
        if probar:
            break   # el primero va solo, para comprobar que no le quita el punto verde


def _crm_fondo(args, estado):
    try:
        ronda(args, estado)
    except Exception as e:  # noqa: BLE001
        print(f"{datetime.now():%H:%M:%S} ! CRM fallido: {type(e).__name__ if SILENCIOSO else e}")


def guardar_estado(estado):
    os.makedirs(os.path.dirname(ESTADO), exist_ok=True)
    json.dump(dict(estado), open(ESTADO, "w"))


def ronda_cotizar(args, estado):
    """Cada minuto: cotiza a los clientes que acaban de mandar fotos y nadie les ha respondido el precio."""
    _, convs = logichat.request("GET", "/cliente/meta/conversations")
    logichat.sembrar(convs)
    ahora = time.time()
    activos = [c for c in (convs if isinstance(convs, list) else [])
               if c.get("from") and not c.get("closed")
               and ahora - (c.get("lastTs") or 0) / 1000 < cotizador.MAX_ANTIGUEDAD_S]
    # Regla del dueño (06/12): NUNCA abrir un chat sin leer (abrirlo le quita el punto verde a la asesora y
    # se le pierden los pedidos). Se atiende apenas ella lo abra. El bot de Logichat sí sigue respondiendo.
    candidatos = [c for c in activos if (c.get("lastTs") or 0) > estado.get("chk:" + c["from"], 0)
                  and not c.get("unread")]
    # Una foto sola no actualiza la hora del chat en Logichat: los chats "calientes" (catálogo enviado,
    # sin pedido aún) se revisan igual cada 3 minutos durante 3 horas.
    vistos = {c["from"] for c in candidatos}
    solo_postventa = set()
    sondeos = 0
    for c in sorted(activos, key=lambda c: estado.get("poll:" + c["from"], 0)):
        if sondeos >= 30:   # tope por minuto para no saturar la API de Logichat
            break
        # (también los que acaban de comprar: la venta adicional sale 3 min después del pedido registrado)
        if c.get("unread"):
            continue   # punto verde: solo lo quita la asesora al abrirlo (regla del dueño 05/12)
        if c["from"] in vistos or (c.get("stageName") or "") not in ("Lead", "Pedido", "", ventas_datos.ETAPA_VENTA):
            continue
        if ahora - (c.get("lastTs") or 0) / 1000 > 3 * 3600:
            continue
        if ahora - estado.get("poll:" + c["from"], 0) >= 180:
            estado["poll:" + c["from"]] = ahora
            candidatos.append(c)
            if (c.get("stageName") or "") == ventas_datos.ETAPA_VENTA:
                solo_postventa.add(c["from"])   # ya compró: este sondeo es solo para la venta adicional
            sondeos += 1
    convs_ok = [c for c in (convs if isinstance(convs, list) else []) if c.get("from")]
    if args.modo == "sombra":
        # Alertas a la asesora (pedidos y dudas importantes) sin abrir ningún chat.
        try:
            alertas.repartir(convs_ok, estado, enviar=args.cotizar,
                             log=lambda t: print(f"{datetime.now():%H:%M:%S} 👥 {t}"))
            alertas.ventas_sin_leer(convs_ok, estado, enviar=args.cotizar,
                                    log=lambda t: print(f"{datetime.now():%H:%M:%S} 💰 {t}"))
            alertas.revisar(convs_ok, estado, enviar=args.cotizar,
                            log=lambda t: print(f"{datetime.now():%H:%M:%S} 🔔 {t}"))
            if args.vitrina:
                vitrina_sin_leer(convs_ok, estado, args)
            robot_vivo.revisar(convs_ok, estado, enviar=args.cotizar,
                               log=lambda t: print(f"{datetime.now():%H:%M:%S} 🤖 {t}"))
        except Exception as e:  # noqa: BLE001
            print(f"{datetime.now():%H:%M:%S} ! alertas: {type(e).__name__}")
    pend_desp = despacho.BODEGA and any((c.get("stageName") or "") == despacho.ETAPA
                                        and not estado.get("desp:" + c["from"]) for c in convs_ok)
    pend_venta = any((c.get("stageName") or "") in ventas_meta.ETAPAS_VENTA and c.get("ctwaData")
                     and estado.get("venta:" + c["from"]) != "ok" for c in convs_ok)
    if not candidatos and not pend_desp and not pend_venta:
        return
    _, data = logichat.request("GET", "/cliente/data")
    crm = data.get("crm_contacts", {}) if isinstance(data, dict) else {}
    if args.modo == "sombra" and time.time() - estado.get("seg:ronda", 0) >= 300:
        # Recuperar clientes calientes (los seguimientos de Logichat casi no salen): cada 5 min.
        estado["seg:ronda"] = time.time()
        try:
            seguimiento.ronda(convs_ok, crm, estado, enviar=args.cotizar, enviar_fn=cotizador.enviar,
                              log=lambda t: print(f"{datetime.now():%H:%M:%S} 🔁 {t}"))
        except Exception as e:  # noqa: BLE001
            print(f"{datetime.now():%H:%M:%S} ! seguimiento: {type(e).__name__}")
    if pend_venta:
        ventas_meta.revisar(convs_ok, crm, estado, enviar=args.cotizar,
                            log=lambda t: print(f"{datetime.now():%H:%M:%S} 📈 {t}"))
    if pend_desp:
        despacho.revisar(convs_ok, crm, estado, enviar=args.cotizar,
                         log=lambda t: print(f"{datetime.now():%H:%M:%S} 📦 {t if not SILENCIOSO or 'prueba' not in t else 'prueba'}"))
    if args.modo == "sombra":
        # «👀 Por revisar» a todo chat sin leer, ANTES de abrirlo (regla del dueño 04/12).
        for c in activos:
            if c.get("unread") and c["from"] != despacho.BODEGA:
                if revision.sin_abrir(c["from"], {**c, **crm.get(c["from"], {})}, c, estado):
                    print(f"{datetime.now():%H:%M:%S} 🏷️ {revision.POR_REVISAR} (sin leer)")
    for conv in candidatos:
        try:
            tel = conv["from"]
            st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
            msgs = normalizar(msgs)
            if st != 200 or not isinstance(msgs, list):
                continue
            contacto = {**conv, **crm.get(tel, {})}
            if tel != despacho.BODEGA and avisar_video(tel, contacto, msgs, estado, enviar=args.cotizar):
                print(f"{datetime.now():%H:%M:%S} 🎥 pidió video/videollamada → nota para el asesor")
            if tel != despacho.BODEGA and avisar_pago(tel, contacto, msgs, estado, enviar=args.cotizar):
                print(f"{datetime.now():%H:%M:%S} 💳 eligió pago que hace el asesor → nota y «Por revisar»")
            if tel != despacho.BODEGA:
                # Regla del dueño (04/12): venta adicional SOLO después de comprar, una vez por pedido.
                asesora = bool(contacto.get("iaDisabled"))
                oferta = postventa.evaluar(tel, {**contacto, "iaDisabled": False}, msgs, estado)
                if oferta and asesora:
                    # La asesora tiene el chat (IA apagada): no se le escribe al cliente, se le deja la idea a ella.
                    if args.cotizar:
                        nota = "🎁 VENTA ADICIONAL para ofrecer: " + oferta
                        campos = {"notes": (nota + "\n\n" + (contacto.get("notes") or "")).strip(),
                                  "updatedAt": int(time.time() * 1000)}
                        logichat.request("PATCH", f"/api/contacts/{tel}", campos)
                        contacto["notes"] = campos["notes"]
                    print(f"{datetime.now():%H:%M:%S} 🎁 venta adicional → nota para la asesora" + ("" if args.cotizar else " (prueba)"))
                elif oferta:
                    if args.cotizar:
                        ok, _ = cotizador.enviar(tel, oferta, contacto)
                        print(f"{datetime.now():%H:%M:%S} 🎁 venta adicional después de comprar" + ("" if ok else " (no se pudo enviar)"))
                    else:
                        print(f"{datetime.now():%H:%M:%S} 🎁 (prueba) enviaría: {oferta}")
            if tel != despacho.BODEGA:
                # Datos por partes (regla del dueño 06/12): tras 2 min callado, pedir solo lo que falta.
                falta = datos_pendientes.evaluar(tel, contacto, msgs, estado)
                if falta:
                    if args.cotizar:
                        ok, _ = cotizador.enviar(tel, falta, contacto)
                        print(f"{datetime.now():%H:%M:%S} 📝 datos incompletos → pedí lo que falta" + ("" if ok else " (no se pudo enviar)"))
                    else:
                        print(f"{datetime.now():%H:%M:%S} 📝 (prueba) {falta}")
            if tel in solo_postventa:
                continue   # sondeo de un chat que ya compró: no se cotiza ni se mandan fotos por esto
            if tel != despacho.BODEGA and args.modo == "sombra":
                # Semáforo del asesor: «👀 Por revisar» solo si necesita a una persona; se quita sola cuando el asesor escribe.
                cambios = revision.actualizar(tel, contacto, msgs, estado)
                if cambios:
                    print(f"{datetime.now():%H:%M:%S} 🏷️ " + ", ".join(cambios))
            if tel != despacho.BODEGA and args.modo == "sombra":
                if revisar_precio.revisar(tel, contacto, msgs, estado, aplicar=args.cotizar):
                    print(f"{datetime.now():%H:%M:%S} ⚠️ pedido con precio que no cuadra → nota y «Por revisar»")
            if tel != despacho.BODEGA:
                valor = ventas_datos.revisar(tel, contacto, msgs, enviar=args.cotizar)
                if valor is not None:
                    estado["chk:" + tel] = conv.get("lastTs") or 0
                    print(f"{datetime.now():%H:%M:%S} 💰 venta: datos completos → {ventas_datos.ETAPA_VENTA}"
                          f" (${valor:,})" + ("" if args.cotizar else " (prueba)"))
                    alertas.avisar_datos(dict(conv, **{"from": tel}), estado, enviar=args.cotizar, valor=valor,
                                         log=lambda t: print(f"{datetime.now():%H:%M:%S} 🔔 {t}"))
                    continue
            if tel != despacho.BODEGA:
                # Regla del dueño (12/12): pidió el catálogo y en 2 min nadie le mandó el enlace → se lo manda el sistema.
                cat = catalogo.evaluar(tel, contacto, msgs, estado)
                if cat:
                    estado["catg:" + tel] = time.time()
                    if args.cotizar:
                        ok, _ = cotizador.enviar(tel, cat, contacto)
                        print(f"{datetime.now():%H:%M:%S} 📒 pidió catálogo y no le llegó el enlace → enviado" + ("" if ok else " (no se pudo)"))
                    else:
                        print(f"{datetime.now():%H:%M:%S} 📒 (prueba) mandaría el catálogo")
                    continue
            if tel != despacho.BODEGA:
                # Pedido del dueño (12/12): si el bot escribió un precio fuera de la tabla, se corrige de una.
                fix = revisar_precio.corregir(tel, contacto, msgs, estado)
                if fix:
                    if args.cotizar:
                        ok, _ = cotizador.enviar(tel, fix, contacto)
                        print(f"{datetime.now():%H:%M:%S} 💲 precio corregido al cliente" + ("" if ok else " (no se pudo)"))
                    else:
                        print(f"{datetime.now():%H:%M:%S} 💲 (prueba) {fix}")
            pedido_fotos = vitrina.evaluar(tel, contacto, msgs, estado, CATALOGOS) if args.vitrina else None
            if pedido_fotos:
                carpetas, prod, talla, ts_ped = pedido_fotos
                estado["vit:" + tel] = ts_ped
                estado["chk:" + tel] = conv.get("lastTs") or 0
                quien = "chat" if SILENCIOSO else tel
                if args.cotizar:
                    # Se envía en segundo plano: el resto de chats sigue atendiéndose mientras salen las fotos.
                    estado["vitn:" + tel] = {"ts": int(time.time() * 1000), "producto": prod, "refs": []}
                    _HILOS_VITRINA.append(_POOL_VITRINA.submit(_vitrina_fondo, tel, carpetas, prod, talla, estado, quien))
                else:
                    print(f"{datetime.now():%H:%M:%S} 🖼️ (prueba) enviaría fotos de {prod} {talla} a {quien}")
                continue
            texto, motivo = cotizador.evaluar(tel, contacto, msgs, estado, CATALOGOS, PRECIOS,
                                              cantidad_escrita, RE_DIRECCION)
            if motivo != "todavía mandando fotos":
                estado["chk:" + tel] = conv.get("lastTs") or 0
            if not texto:
                continue
            quien = "chat" if SILENCIOSO else tel
            if args.cotizar:
                ok, st = cotizador.enviar(tel, texto, contacto)
                if ok:
                    estado[motivo] = [m for m in msgs if m.get("type") == "image"][-1].get("ts")
                print(f"{datetime.now():%H:%M:%S} 💬 cotización {'enviada' if ok else 'FALLÓ ' + str(st)} a {quien}")
            else:
                print(f"{datetime.now():%H:%M:%S} 💬 (prueba) cotizaría a {quien}: {texto if not SILENCIOSO else ''}")
        except Exception as e:  # noqa: BLE001
            # Un chat con datos raros no frena la ronda de todos los demás.
            print(f"{datetime.now():%H:%M:%S} ! chat saltado: {type(e).__name__}")
    if args.modo == "sombra":
        guardar_estado(estado)


def hay_conexion(intentos=3, espera=8):
    """¿Esta máquina alcanza a Logichat? 23/12: 13 de 60 rondas se perdían enteras (8 min de reintentos)."""
    import socket
    from urllib.parse import urlparse
    u = urlparse(logichat.BASE)
    for _ in range(intentos):
        try:
            socket.create_connection((u.hostname, u.port or 443), timeout=espera).close()
            return True
        except OSError:
            time.sleep(2)
    return False


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--modo", choices=["prueba", "sombra"], default="prueba")
    p.add_argument("--horas", type=float, default=24)
    p.add_argument("--max", type=int, default=30)
    p.add_argument("--chat")
    p.add_argument("--silencio", type=float, default=10)
    p.add_argument("--vigilar", type=int, default=0, help="segundos entre revisiones de fotos (0 = una ronda)")
    p.add_argument("--cotizar", action="store_true", help="enviar de verdad las cotizaciones por WhatsApp")
    p.add_argument("--vitrina", action="store_true", help="enviar fotos de Drive cuando el cliente las pida")
    p.add_argument("--duracion", type=int, default=0, help="segundos máximos de ejecución (0 = sin límite)")
    p.add_argument("--cada-crm", type=int, default=600, help="segundos entre actualizaciones del CRM")
    args = p.parse_args()
    if args.vigilar and not hay_conexion():
        # Salir ya: el flujo encadena la siguiente ronda en otra máquina. La pausa evita relanzar sin parar.
        print(f"{datetime.now():%H:%M:%S} ! esta máquina no conecta con Logichat: sigue la próxima ronda")
        time.sleep(45)
        return
    inicio, ultimo_crm = time.time(), 0
    estado = json.load(open(ESTADO)) if (args.modo == "sombra" and os.path.exists(ESTADO)) else {}
    salida = None
    hilo_crm = None
    while True:
        try:
            ronda_cotizar(args, estado)
            # El CRM revisa decenas de chats y tarda minutos: va en segundo plano para no frenar
            # las cotizaciones, las fotos y las ventas, que se revisan cada minuto.
            if time.time() - ultimo_crm >= args.cada_crm and not (hilo_crm and hilo_crm.is_alive()):
                if args.vigilar:
                    hilo_crm = threading.Thread(target=_crm_fondo, args=(args, estado), daemon=True)
                    hilo_crm.start()
                else:
                    salida = ronda(args, estado)
                ultimo_crm = time.time()
        except Exception as e:  # noqa: BLE001
            print(f"{datetime.now():%H:%M:%S} ! ronda fallida: {type(e).__name__ if SILENCIOSO else e}")
            if not args.vigilar:
                raise SystemExit(1)
        if not args.vigilar or (args.duracion and time.time() - inicio + args.vigilar > args.duracion):
            if salida and not SILENCIOSO:
                print("Informe:", salida)
            limite = time.time() + 60
            for h in _HILOS_VITRINA:
                try:
                    h.result(timeout=max(1, limite - time.time()))
                except Exception:  # noqa: BLE001
                    pass
            if hilo_crm:
                hilo_crm.join(timeout=max(1, limite - time.time()))
            if args.modo == "sombra":
                guardar_estado(estado)
            break
        time.sleep(args.vigilar)


if __name__ == "__main__":
    main()
