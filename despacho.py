"""Envío automático de pedidos a bodega.

Cuando un asesor mueve el chat a la etapa de despacho (por defecto "Despacho"), se envía al WhatsApp
de bodega un mensaje con el pedido para empacar y las fotos que eligió el cliente. Una sola vez por pedido.

Configuración (variables de entorno / secretos de GitHub):
  BODEGA_TELEFONO   número de WhatsApp de bodega, con indicativo (ej. 573001234567). Sin él, no hace nada.
  DESPACHO_ETAPA    etapa que dispara el envío (por defecto "Despacho").
Nota: WhatsApp solo deja escribirle a un número que le haya escrito al WhatsApp de la tienda en las
últimas 24 horas. Bodega debe mandar cualquier mensaje (ej. "hola") cada mañana para abrir la ventana.
"""
import os
import re
import time

import logichat

BODEGA = re.sub(r"\D", "", os.environ.get("BODEGA_TELEFONO", ""))
ETAPA = os.environ.get("DESPACHO_ETAPA", "Despacho")
RE_RESUMEN = re.compile(r"pedido qued[oó] registrado", re.I)


def _saliente(m):
    return bool(m.get("fromAI") or m.get("fromMe"))


def armar_pedido(conv, contacto, msgs):
    nombre = contacto.get("name") or conv.get("pushName") or ""
    tel = conv["from"]
    resumen = next((m.get("text") for m in reversed(msgs)
                    if _saliente(m) and RE_RESUMEN.search(m.get("text") or "")), "")
    if resumen:
        cuerpo = re.sub(r"^.*?registrado:\s*", "", resumen, flags=re.S)
        cuerpo = re.sub(r"\n?Ya lo pasamos a bodega.*$", "", cuerpo, flags=re.S).strip()
    else:
        nota = contacto.get("notes") or ""
        cuerpo = nota.split("── fin IA ──")[0].replace("── 🤖 Vendedor IA ──", "").strip() or "(sin resumen: ver chat)"
    valor = contacto.get("dealValue") or 0
    contra = re.search(r"contra ?entrega|al recibir", resumen or contacto.get("notes") or "", re.I)
    lineas = [f"📦 PEDIDO PARA EMPACAR — {nombre} ({tel})", cuerpo]
    if valor:
        lineas.append(f"💰 {'COBRAR AL ENTREGAR' if contra else 'Valor'}: ${valor:,}".replace(",", "."))
    lineas.append(f"Asesor: {contacto.get('advisorName') or '-'}")
    return "\n".join(lineas)


def fotos_elegidas(msgs):
    """Fotos del cliente después del último catálogo enviado (su selección)."""
    i_cat = max((i for i, m in enumerate(msgs) if _saliente(m) and "drive.google.com" in (m.get("text") or "")),
                default=-1)
    return [m["mediaUrl"] for m in msgs[i_cat + 1:]
            if m.get("type") == "image" and not _saliente(m) and m.get("mediaUrl")][:10]


def revisar(convs, crm, estado, enviar=True, log=print):
    if not BODEGA:
        return
    en_despacho = [c for c in convs if c.get("from") and (c.get("stageName") or "") == ETAPA]
    if "desp:init" not in estado:
        # Primera vez: los que ya estaban en Despacho no se reenvían.
        for c in en_despacho:
            estado["desp:" + c["from"]] = c.get("lastTs") or 1
        estado["desp:init"] = int(time.time())
        log(f"despacho: {len(en_despacho)} pedidos previos marcados como ya enviados")
        return
    for conv in en_despacho:
        tel = conv["from"]
        if estado.get("desp:" + tel) or conv.get("unread"):
            continue   # sin leer: no se abre (punto verde de la asesora)
        st, msgs = logichat.request("GET", f"/cliente/meta/messages/{tel}")
        if st != 200 or not isinstance(msgs, list):
            continue
        texto = armar_pedido(conv, {**conv, **crm.get(tel, {})}, msgs)
        fotos = fotos_elegidas(msgs)
        if not enviar:
            log("despacho (prueba): enviaría a bodega:\n" + texto + f"\n+ {len(fotos)} fotos")
            continue
        st, r = logichat.request("POST", f"/cliente/meta/send/{BODEGA}", {"to": BODEGA, "text": texto})
        ok = st == 200 and isinstance(r, dict) and r.get("ok", True) and not r.get("windowClosed")
        if not ok:
            log(f"despacho: NO se pudo enviar a bodega (¿ventana de 24 h cerrada?) — {st}")
            continue
        for url in fotos:
            logichat.request("POST", f"/cliente/meta/send/{BODEGA}", {"to": BODEGA, "mediaUrl": url, "mediaType": "image"})
        estado["desp:" + tel] = conv.get("lastTs") or int(time.time() * 1000)
        log(f"despacho: pedido enviado a bodega con {len(fotos)} fotos")
