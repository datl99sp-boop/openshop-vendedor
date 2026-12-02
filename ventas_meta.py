"""Reporta a Meta Ads cada venta confirmada de un chat que vino de un anuncio (botón «Marcar venta» de Logichat).

Cuando un chat llega a una etapa de venta confirmada (por defecto Despacho, Pagado, Transito, Entregado o
Liquidado) y tiene valor del negocio, se llama una sola vez a /cliente/meta/conversations/{tel}/mark-sale.
Así Meta aprende qué anuncios traen compradores (objetivo «Maximizar compras mediante mensajes»).
"""
import json
import os
import time
import urllib.error
import urllib.request

import logichat

# Envío directo a Meta (API de Conversiones para mensajería), sin depender de Logichat.
DATASET_ID = os.environ.get("META_DATASET_ID", "3822092381300747")      # pixel «compra»
WABA_ID = os.environ.get("META_WABA_ID", "1288442420144697")            # WhatsApp Business Account de VENTAS
PAGE_ID = os.environ.get("META_PAGE_ID", "1357797937422720")            # página OPEN SHOP (vinculada al pixel)
CAPI_TOKEN = os.environ.get("META_CAPI_TOKEN", "")
GRAPH = "https://graph.facebook.com/v21.0"


def enviar_compra_directa(tel, ctwa, valor):
    """Evento Purchase a Meta con el clic del anuncio (ctwa_clid). Prueba con la cuenta de WhatsApp
    y, si el pixel no la tiene vinculada, con la página de Facebook vinculada."""
    ok, detalle = _enviar(tel, ctwa, valor, {"whatsapp_business_account_id": WABA_ID})
    if not ok and "2804132" in str(detalle):
        ok, detalle = _enviar(tel, ctwa, valor, {"page_id": PAGE_ID})
    return ok, detalle


def _enviar(tel, ctwa, valor, cuenta):
    evento = {
        "event_name": "Purchase",
        "event_time": int(time.time()),
        "event_id": f"openshop-venta-{tel}",            # evita duplicados si se envía dos veces
        "action_source": "business_messaging",
        "messaging_channel": "whatsapp",
        "user_data": {**cuenta, "ctwa_clid": ctwa.get("ctwaClid", "")},
        "custom_data": {"currency": "COP", "value": valor},
    }
    cuerpo = json.dumps({"data": [evento], "access_token": CAPI_TOKEN}).encode()
    req = urllib.request.Request(f"{GRAPH}/{DATASET_ID}/events", data=cuerpo, method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.loads(r.read().decode())
            return resp.get("events_received") == 1, resp
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read().decode()).get("error", {})
            detalle = f"{err.get('error_subcode')} {err.get('error_user_title', '')}: {err.get('error_user_msg') or err.get('message')}"
        except Exception:  # noqa: BLE001
            detalle = f"HTTP {e.code}"
        return False, detalle.replace(CAPI_TOKEN, "***") if CAPI_TOKEN else detalle

ETAPAS_VENTA = {e.strip() for e in os.environ.get(
    "VENTA_ETAPAS", "GestionarPedido,Despacho,Pagado,Transito,Entregado,Liquidado").split(",")}


def ya_reportada(contacto):
    """Logichat guarda ctwaData.saleSentAt cuando la venta se reporta (a mano o por API)."""
    return bool((contacto.get("ctwaData") or {}).get("saleSentAt"))


def revisar(convs, crm, estado, enviar=True, log=print):
    for c in convs:
        tel = c.get("from") or ""
        if (c.get("stageName") or "") not in ETAPAS_VENTA or estado.get("venta:" + tel) == "ok":
            continue
        contacto = {**c, **crm.get(tel, {})}
        if not (contacto.get("ctwaData") or c.get("ctwaData")):
            continue                      # no vino de un anuncio: Meta no lo puede atribuir
        if ya_reportada(crm.get(tel, {})):
            estado["venta:" + tel] = "ok"
            continue
        valor = contacto.get("dealValue") or 0
        if not valor:
            continue                      # se reporta apenas el pedido tenga valor
        if str(estado.get("venta:" + tel, "")).startswith("error") and estado.get("venta_int3:" + tel, 0) >= 3:
            continue
        if not enviar:
            log(f"ventas Meta (prueba): reportaría venta de ${valor:,}")
            continue
        ctwa = crm.get(tel, {}).get("ctwaData") or c.get("ctwaData") or {}
        if CAPI_TOKEN and ctwa.get("ctwaClid"):
            ok, r = enviar_compra_directa(tel, ctwa, valor)
            st = 200 if ok else 400
        else:
            st, r = logichat.request("POST", f"/cliente/meta/conversations/{tel}/mark-sale",
                                     {"value": valor, "currency": "COP"})
            ok = st == 200 and isinstance(r, dict) and r.get("ok")
        if not ok and "Pixel" in str(r):
            # Falta configurar el Pixel en Logichat: se reintenta sin gastar intentos cuando lo configuren.
            if not estado.get("venta:falta_pixel"):
                log("ventas Meta: falta configurar el Pixel de Meta en Logichat; se reportarán apenas esté")
            estado["venta:falta_pixel"] = 1
            return
        estado.pop("venta:falta_pixel", None)
        estado["venta:" + tel] = "ok" if ok else f"error {st}"
        estado["venta_int3:" + tel] = estado.get("venta_int3:" + tel, 0) + 1
        log(f"ventas Meta: venta de ${valor:,} {'reportada ✅' if ok else 'NO reportada: ' + str(r)[:400]}")
