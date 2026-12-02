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


def revisar(convs, crm, estado, enviar=True, log=print):
    vendidos = [c for c in convs if c.get("from") and (c.get("stageName") or "") in ETAPAS_VENTA]
    if "venta:init" not in estado:
        # Primera vez: las ventas que ya estaban no se reportan (pudieron marcarse a mano).
        for c in vendidos:
            estado["venta:" + c["from"]] = 1
        estado["venta:init"] = int(time.time())
        log(f"ventas Meta: {len(vendidos)} ventas previas marcadas como ya reportadas")
        return
    for c in vendidos:
        tel = c["from"]
        if estado.get("venta:" + tel):
            continue
        contacto = {**c, **crm.get(tel, {})}
        valor = contacto.get("dealValue") or 0
        if not contacto.get("ctwaData") and not c.get("ctwaData"):
            estado["venta:" + tel] = "sin-anuncio"
            continue
        if not valor:
            continue  # se reporta cuando el pedido tenga valor
        if not enviar:
            log(f"ventas Meta (prueba): reportaría venta de ${valor:,}")
            continue
        st, r = logichat.request("POST", f"/cliente/meta/conversations/{tel}/mark-sale",
                                 {"value": valor, "currency": "COP"})
        ok = st == 200 and isinstance(r, dict) and r.get("ok")
        estado["venta:" + tel] = "ok" if ok else f"error {st}"
        log(f"ventas Meta: venta de ${valor:,} {'reportada' if ok else 'NO reportada: ' + str(r)[:80]}")
