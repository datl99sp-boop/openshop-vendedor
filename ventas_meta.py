"""Reporta a Meta Ads cada venta confirmada de un chat que vino de un anuncio (botón «Marcar venta» de Logichat).

Cuando un chat llega a una etapa de venta confirmada (por defecto Despacho, Pagado, Transito, Entregado o
Liquidado) y tiene valor del negocio, se llama una sola vez a /cliente/meta/conversations/{tel}/mark-sale.
Así Meta aprende qué anuncios traen compradores (objetivo «Maximizar compras mediante mensajes»).
"""
import os
import time

import logichat

ETAPAS_VENTA = {e.strip() for e in os.environ.get(
    "VENTA_ETAPAS", "Despacho,Pagado,Transito,Entregado,Liquidado").split(",")}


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
        if str(estado.get("venta:" + tel, "")).startswith("error") and estado.get("venta_int:" + tel, 0) >= 3:
            continue
        if not enviar:
            log(f"ventas Meta (prueba): reportaría venta de ${valor:,}")
            continue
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
        estado["venta_int:" + tel] = estado.get("venta_int:" + tel, 0) + 1
        log(f"ventas Meta: venta de ${valor:,} {'reportada ✅' if ok else 'NO reportada: ' + str(r)[:100]}")
