"""Alertas a la asesora por WhatsApp: pedidos nuevos y dudas importantes (pedido del dueño 06/12).

Sin abrir ningún chat (el punto verde no se toca): solo mira la lista de conversaciones de Logichat
(último mensaje, etapa) cada minuto.
- 🛍️ PEDIDO: el bot escribió «Tu pedido quedó registrado», el cliente mandó sus datos de envío,
  o el chat pasó a la etapa de venta (GestionarPedido).
- ❓ DUDA IMPORTANTE: pide asesor/persona, reclamo, cambio, garantía, guía, pago o comprobante, cancelar.
Se envía desde la línea de Logichat al WhatsApp de la asesora (variable ALERTA_ASESORA, nunca en el repo).
WhatsApp solo deja escribirle si ella le escribió a la línea en las últimas 24 h: si la ventana está
cerrada, la alerta no sale (queda en el registro).
"""
import os
import re
import time

import logichat
import ventas_datos as vd

DESTINO = re.sub(r"\D", "", os.environ.get("ALERTA_ASESORA", ""))
RE_PEDIDO_BOT = re.compile(r"pedido qued[oó] registrad", re.I)
RE_ASESOR_BOT = re.compile(r"(le aviso|ya le paso|te comunico|te paso) (al|con (el|un|una)) asesor", re.I)
RE_DUDA = re.compile(r"\b(reclam\w*|no me ha llegado|no ha llegado|no me lleg\w*|devoluci\w*|devolver|cambiar|"
                     r"cambio de talla|garant\w*|estafa|asesor\w*|persona real|humano|ll[aá]m(ame|enme)|urgente|"
                     r"transfer[ií]|comprobante|ya pagu[eé]|ya consign\w*|gu[ií]a|d[oó]nde (est[aá]|va) mi pedido|cancelar)",
                     re.I)
REPETIR_S = 6 * 3600
PLANTILLA = "aviso_asesora"   # categoría UTILIDAD, creada 06/12


def _datos(t):
    n = sum(bool(r.search(t)) for r in (vd.RE_CEDULA, vd.RE_TELEFONO, vd.RE_CIUDAD)) + \
        bool(vd.RE_DIRECCION.search(t) and re.search(r"\d", t))
    return n >= 2


def clasificar(c):
    """('pedido'|'duda', motivo) según la fila de la lista de conversaciones, o None."""
    t = (c.get("lastMsg") or "").strip()
    if (c.get("stageName") or "") == vd.ETAPA_VENTA:
        return "pedido", "pasó a venta (GestionarPedido)"
    if not t:
        return None
    if c.get("lastFromClient"):
        if _datos(t):
            return "pedido", "mandó sus datos de envío"
        m = RE_DUDA.search(t)
        if m:
            return "duda", f"escribió «{m.group(0)}»"
        return None
    if RE_PEDIDO_BOT.search(t):
        return "pedido", "el bot le registró el pedido"
    if RE_ASESOR_BOT.search(t):
        return "duda", "pidió hablar con un asesor"
    return None


def mensaje(c, tipo, motivo):
    tel = c.get("from") or ""
    nombre = (c.get("pushName") or c.get("name") or "Cliente").strip()
    cab = "🛍️ PEDIDO NUEVO" if tipo == "pedido" else "❓ DUDA IMPORTANTE"
    ultimo = re.sub(r"\s+", " ", c.get("lastMsg") or "")[:120]
    return (f"{cab}\n{nombre} · {tel}\n{motivo[:1].upper() + motivo[1:]}: «{ultimo}»\n"
            f"Búscalo en Logichat por el número 👆")


def _limpio(t, n):
    # Meta no deja saltos de línea, tabs ni 4+ espacios en los parámetros de plantilla
    return (re.sub(r"\s+", " ", t or "").strip() or "-")[:n]


def por_plantilla(c, tipo, motivo):
    """Envía la alerta con la plantilla de utilidad aprobada (sirve aunque la asesora no haya escrito en 24 h)."""
    ultimo = _limpio(c.get("lastMsg"), 100)
    params = ["PEDIDO NUEVO" if tipo == "pedido" else "DUDA IMPORTANTE",
              _limpio(c.get("pushName") or c.get("name") or "Cliente", 40),
              _limpio(c.get("from"), 20),
              _limpio(f"{motivo}: {ultimo}", 200)]
    comp = [{"type": "body", "parameters": [{"type": "text", "text": p} for p in params]}]
    st, res = logichat.request("POST", "/cliente/meta/templates/send",
                               {"to": DESTINO, "templateName": PLANTILLA, "language": "es", "components": comp})
    if not (st == 200 and isinstance(res, dict) and res.get("ok")):
        print(f"plantilla aviso_asesora no salió: {st} {str(res)[:200]}")
        return False
    return True


def revisar(convs, estado, enviar, log=print, ahora=None):
    """Una alerta por chat y tipo cada 6 h. Devuelve cuántas salieron."""
    ahora = ahora or time.time()
    salieron = 0
    for c in convs:
        tel = c.get("from") or ""
        if not tel or tel == DESTINO or ahora - (c.get("lastTs") or 0) / 1000 > 3600:
            continue
        r = clasificar(c)
        if not r:
            continue
        tipo, motivo = r
        clave = f"alerta:{tipo}:{tel}"
        if ahora - estado.get(clave, 0) < REPETIR_S:
            continue
        if motivo.startswith("pasó a venta"):
            if estado.get("alerta:etapa:" + tel):
                continue   # la etapa de venta se avisa una sola vez
            estado["alerta:etapa:" + tel] = ahora
        if estado.get("alerta:init") is None:
            continue   # primera ronda: solo marcar
        texto = mensaje(c, tipo, motivo)
        if enviar and DESTINO:
            # Primero la plantilla de utilidad aviso_asesora: llega aunque ella no haya escrito en 24 h.
            # (El texto libre devuelve 200 pero Meta lo marca «failed» con la ventana cerrada: 06/12 se
            # perdieron así todas las alertas.)
            ok = por_plantilla(c, tipo, motivo)
            if not ok:
                st, res = logichat.request("POST", f"/cliente/meta/send/{DESTINO}", {"to": DESTINO, "text": texto})
                ok = st == 200 and isinstance(res, dict) and res.get("ok", True) and not res.get("windowClosed")
            log(f"alerta {tipo} → asesora" + ("" if ok else " (no salió: ventana cerrada y plantilla no disponible)"))
            if not ok:
                estado[clave] = ahora - REPETIR_S + 600   # reintentar en 10 min
                continue
            salieron += 1
        else:
            log(f"(prueba) alerta {tipo}: {motivo}")
        estado[clave] = ahora
    if estado.get("alerta:init") is None:
        for c in convs:
            r = clasificar(c)
            if r and c.get("from"):
                estado[f"alerta:{r[0]}:{c['from']}"] = ahora
                if r[1].startswith("pasó a venta"):
                    estado["alerta:etapa:" + c["from"]] = ahora
        estado["alerta:init"] = ahora
    return salieron


# ---------------------------------------------------------------------------------------------
# Ventas en chats SIN LEER (10/12): el sistema no abre esos chats (punto verde), así que antes no
# veía cuando el cliente mandaba sus datos y el pedido se quedaba sin asesora. Ahora se guarda cada
# mensaje del cliente que aparece en la lista (vista previa) y, si entre ellos están los datos de
# envío (dirección con número + celular o cédula), el chat pasa a GestionarPedido con la asesora,
# sin abrirlo. La alerta 🛍️ sale en la siguiente ronda («pasó a venta»).
PREVIA_S = 3 * 3600


def _datos_juntos(textos):
    """¿Entre los mensajes del cliente están sus datos de envío?"""
    for t in textos:   # un solo mensaje con 3 o más datos
        n = sum(bool(r.search(t)) for r in (vd.RE_NOMBRE, vd.RE_CEDULA, vd.RE_TELEFONO, vd.RE_CIUDAD)) + \
            bool(vd.RE_DIRECCION.search(t) and re.search(r"\d", t))
        if n >= 3:
            return True
    todo = " \n ".join(textos)
    con_dir = any(vd.RE_DIRECCION.search(t) and re.search(r"\d", t) for t in textos)
    return con_dir and bool(vd.RE_TELEFONO.search(todo) or vd.RE_CEDULA.search(todo))


def _contacto(tel):
    st, cs = logichat.request("GET", "/api/contacts")
    if st != 200:
        return None
    cs = cs.get("contacts") if isinstance(cs, dict) else cs
    return next((c for c in (cs or []) if tel in (str(c.get("phone") or ""), str(c.get("id") or ""))), None)


def ventas_sin_leer(convs, estado, enviar, log=print, ahora=None):
    """Pasa a venta los chats sin leer donde el cliente ya mandó sus datos. Devuelve cuántos."""
    ahora = ahora or time.time()
    movidos = 0
    for c in convs:   # venta sin asesora (p. ej. la movieron a mano o el flujo no la asignó): a la asesora
        tel = c.get("from") or ""
        if (enviar and tel and (c.get("stageName") or "") == vd.ETAPA_VENTA and not c.get("advisorId")
                and ahora - estado.get("sinasesor:" + tel, 0) > 3600):
            estado["sinasesor:" + tel] = ahora
            _, asesor = vd._etapa_y_asesor()
            if asesor:
                st, _ = logichat.request("PATCH", f"/api/contacts/{tel}",
                                         {"advisorId": asesor["id"], "advisorName": asesor["name"],
                                          "updatedAt": int(ahora * 1000)})
                if st == 200:
                    c.update(advisorId=asesor["id"], advisorName=asesor["name"])
                    log(f"venta sin asesora → {asesor['name']}")
    for c in convs:
        tel = c.get("from") or ""
        if not tel or tel == DESTINO or not c.get("unread"):
            continue
        if (c.get("stageName") or "") not in vd.ETAPAS_ANTES or estado.get("ventasl:" + tel):
            continue
        ts = (c.get("lastTs") or 0) / 1000
        if ahora - ts > PREVIA_S:
            continue
        t = (c.get("lastMsg") or "").strip()
        previas = [x for x in estado.get("previa:" + tel, []) if ahora - x[0] < PREVIA_S]
        if t and (not previas or previas[-1][1] != t):
            previas.append([ts, t[:600]])
        estado["previa:" + tel] = previas[-12:]
        if not _datos_juntos([x[1] for x in previas]):
            continue
        estado["ventasl:" + tel] = ahora
        if not enviar:
            log("(prueba) venta en chat sin leer: pasaría a GestionarPedido")
            continue
        etapa, asesor = vd._etapa_y_asesor()
        contacto = _contacto(tel)
        if not etapa or contacto is None:
            estado.pop("ventasl:" + tel, None)   # reintentar en la siguiente ronda
            continue
        campos = {"stageId": etapa["id"], "stageName": etapa["name"], "updatedAt": int(ahora * 1000)}
        if asesor and not contacto.get("advisorId"):
            campos.update(advisorId=asesor["id"], advisorName=asesor["name"])
        nota = (f"💰 VENTA (datos completos, chat sin leer) {time.strftime('%d/%m %H:%M', time.localtime(ts))}: "
                f"el cliente mandó sus datos de envío. Abrir el chat, poner el valor, validar y despachar.")
        campos["notes"] = (nota + "\n\n" + (contacto.get("notes") or "")).strip()
        st, _ = logichat.request("PATCH", f"/api/contacts/{tel}", campos)
        if st == 200:
            movidos += 1
            log("venta en chat sin leer → GestionarPedido" + (f" ({asesor['name']})" if asesor else ""))
        else:
            estado.pop("ventasl:" + tel, None)
    # limpiar vistas previas viejas
    for k in [k for k in estado if k.startswith("previa:")]:
        if not estado[k] or ahora - estado[k][-1][0] > PREVIA_S:
            del estado[k]
    return movidos
