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
# 11/12: dos asesoras. Cada alerta va a la asesora dueña del chat (si no tiene número, a ALERTA_ASESORA).
DESTINOS = {"yasly": DESTINO, "ximena": re.sub(r"\D", "", os.environ.get("ALERTA_ASESORA_XIMENA", ""))}
NUMEROS_ASESORAS = {n for n in DESTINOS.values() if n}
# 16/12 (dueño): «es solamente este número: ventas y preguntas difíciles». Si ALERTA_UNICO está, TODO va ahí.
UNICO = re.sub(r"\D", "", os.environ.get("ALERTA_UNICO", ""))
if UNICO:
    DESTINO = UNICO
    DESTINOS = {k: UNICO for k in DESTINOS}
    NUMEROS_ASESORAS = NUMEROS_ASESORAS | {UNICO}
ASESORAS = [a.strip() for a in os.environ.get("VENDEDOR_ASESORAS", "Ximena,Yasly").split(",") if a.strip()]
INICIO_REPARTO_MS = 1797035397210   # turnos estrictos desde el pedido del dueño (11/12)


def destino(c):
    return UNICO or DESTINOS.get((c.get("advisorName") or "").strip().lower()) or DESTINO


def avisar_datos(c, estado, enviar, log=print, valor=None, ahora=None):
    """16/12 (dueño): apenas el cliente manda sus datos de envío, avisar de una vez (sin esperar otra ronda)."""
    ahora = ahora or time.time()
    tel = c.get("from") or c.get("phone") or ""
    if not tel or ahora - estado.get("alerta:datos:" + tel, 0) < REPETIR_S:
        return False
    motivo = "VENTA: mandó sus datos de envío" + (f" (${valor:,})".replace(",", ".") if valor else "")
    para = destino(c)
    ok = bool(enviar and para and por_plantilla(c, "pedido", motivo, para))
    log(f"alerta venta (datos) → {'enviada' if ok else ('no salió' if enviar else 'prueba')}")
    if ok or not enviar:
        for k in ("alerta:datos:", "alerta:pedido:", "alerta:etapa:"):
            estado[k + tel] = ahora   # que la ronda normal no la repita
    return ok
RE_PEDIDO_BOT = re.compile(r"pedido qued[oó] registrad", re.I)
# 24/12: el robot dice «le aviso a LA asesora» y solo se detectaba «al asesor» (2 de 11 promesas en 4 días).
RE_ASESOR_BOT = re.compile(r"(le aviso|ya le paso|te comunico|te paso) (a la|al|con (el|la|un|una)) asesor", re.I)
# 24/12 (dueño): los que se quejan, al WhatsApp de Ximena para que lo resuelva.
RE_QUEJA = re.compile(r"no (me )?(lo|la|los|las) (env[ií]en|manden)|cancel(en|e) (eso|el|mi|ese)|ya no quiero (el|ning[uú]n|ese|mi) pedido|"
                      r"sigue en bucaramanga|no avanza|no se mueve|qu[eé] desgaste|mal servicio|p[eé]sim[oa]|me (enga[ñn]aron|robaron|mintieron)|"
                      r"(talla|camiseta|pantaloneta|prenda|pedido|dise[ñn]o)s? (equivocad|que no ped[ií])|(lleg[oó]|vino|mandaron) (mal|dañad|rot|otr)|"
                      r"no era(n)? (la|el|lo|las|los) que ped[ií]|que no ped[ií]|nadie (me )?(responde|contesta)|quejar(me)?\b|pongo la queja", re.I)
RE_DUDA = re.compile(r"\b(reclam\w*|no me ha llegado|no ha llegado|no me lleg\w*|devoluci\w*|devolver|cambiar|"
                     r"cambio de talla|garant\w*|estafa|asesor\w*|persona real|humano|ll[aá]m(ame|enme)|urgente|"
                     r"transfer[ií]|comprobante|ya pagu[eé]|ya consign\w*|gu[ií]a|d[oó]nde (est[aá]|va) mi pedido|cancelar)",
                     re.I)
# Regla del dueño (12/12): de dama solo hay unas camisetas largas y las atiende la asesora.
RE_DAMA = re.compile(r"\b(dama|damas|mujer|mujeres|femenin\w*|para (mi )?(esposa|novia|señora|hija|mam[aá]))\b", re.I)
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
    # La vista previa casi siempre es el último mensaje del cliente (lastFromClient no es confiable).
    if RE_DAMA.search(t) and not t.startswith(("¡Hola! 👋 Te escribimos", "Aviso interno")):
        return "duda", "pregunta por ropa de dama (camisetas largas, las atiende la asesora)"
    if c.get("lastFromClient"):
        if _datos(t):
            return "pedido", "mandó sus datos de envío"
        m = RE_QUEJA.search(t)
        if m:
            return "duda", f"RECLAMO, escribió «{m.group(0)}»"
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


def por_plantilla(c, tipo, motivo, para=None):
    """Envía la alerta con la plantilla de utilidad aprobada (sirve aunque la asesora no haya escrito en 24 h)."""
    ultimo = _limpio(c.get("lastMsg"), 100)
    params = ["PEDIDO NUEVO" if tipo == "pedido" else "DUDA IMPORTANTE",
              _limpio(c.get("pushName") or c.get("name") or "Cliente", 40),
              _limpio(c.get("from"), 20),
              _limpio(f"{motivo}: {ultimo}", 200)]
    comp = [{"type": "body", "parameters": [{"type": "text", "text": p} for p in params]}]
    st, res = logichat.request("POST", "/cliente/meta/templates/send",
                               {"to": para or DESTINO, "templateName": PLANTILLA, "language": "es", "components": comp})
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
        if not tel or tel in NUMEROS_ASESORAS or ahora - (c.get("lastTs") or 0) / 1000 > 3600:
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
        para = destino(c)
        if enviar and para:
            # Primero la plantilla de utilidad aviso_asesora: llega aunque ella no haya escrito en 24 h.
            # (El texto libre devuelve 200 pero Meta lo marca «failed» con la ventana cerrada: 06/12 se
            # perdieron así todas las alertas.)
            ok = por_plantilla(c, tipo, motivo, para)
            if not ok:
                st, res = logichat.request("POST", f"/cliente/meta/send/{para}", {"to": para, "text": texto})
                ok = st == 200 and isinstance(res, dict) and res.get("ok", True) and not res.get("windowClosed")
            log(f"alerta {tipo} → {c.get('advisorName') or 'asesora'}" + ("" if ok else " (no salió: ventana cerrada y plantilla no disponible)"))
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
    for c in convs:
        tel = c.get("from") or ""
        if not tel or tel in NUMEROS_ASESORAS or not c.get("unread"):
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
        etapa, _ = vd._etapa_y_asesor()
        asesor = _elegir(convs, ahora, estado)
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
            avisar_datos(c, estado, enviar, log)
        else:
            estado.pop("ventasl:" + tel, None)
    # limpiar vistas previas viejas
    for k in [k for k in estado if k.startswith("previa:")]:
        if not estado[k] or ahora - estado[k][-1][0] > PREVIA_S:
            del estado[k]
    return movidos


# ---------------------------------------------------------------------------------------------
# Reparto mitad y mitad (11/12). El flujo «asignar asesoras» de Logichat (aleatorio Yasly/Ximena) deja
# los chats con «🎲 Aleatorio» pero SIN asesora real. Aquí se asigna de verdad: cada chat nuevo (o con
# «Aleatorio», o una venta sin asesora) va por turnos: uno para Ximena, uno para Yasly, y así.
# Un chat que ya tiene asesora no se cambia nunca. No abre chats.
_ASES = {}


def _asesoras():
    if not _ASES:
        st, lista = logichat.request("GET", "/api/advisors")
        por_nombre = {(a.get("name") or "").lower(): a for a in (lista if isinstance(lista, list) else [])}
        _ASES["lista"] = [por_nombre[n.lower()] for n in ASESORAS if n.lower() in por_nombre]
    return _ASES["lista"]


def _elegir(convs, ahora, estado=None):
    """Turnos estrictos (pedido del dueño 11/12): uno para cada una, en orden. El turno sale del chat nuevo
    asignado más reciente de la lista (no del estado, que se puede perder entre rondas)."""
    ases = _asesoras()
    if not ases:
        return None
    ids = [a["id"] for a in ases]
    recientes = [c for c in convs if c.get("advisorId") in ids and (c.get("createdAt") or 0) >= INICIO_REPARTO_MS]
    ult = max(recientes, key=lambda c: c.get("createdAt") or 0) if recientes else None
    ultima = ult["advisorId"] if ult else None
    # Un chat viejo asignado en esta misma corrida no cambia el createdAt más reciente: el turno se lleva aquí.
    if _TURNO.get("id") in ids and _TURNO.get("ts", 0) >= ((ult or {}).get("createdAt") or 0):
        ultima = _TURNO["id"]
    i = (ids.index(ultima) + 1) % len(ases) if ultima in ids else 0
    return ases[i]


_TURNO = {}


def repartir(convs, estado, enviar, log=print, ahora=None):
    """Asigna los chats sin asesora real. Devuelve cuántos."""
    ahora = ahora or time.time()
    n = 0
    for c in sorted(convs, key=lambda c: c.get("createdAt") or 0):
        tel = c.get("from") or ""
        if not tel or tel in NUMEROS_ASESORAS or c.get("advisorId"):
            continue
        nuevo = (c.get("createdAt") or 0) >= INICIO_REPARTO_MS
        aleatorio = "aleatorio" in (c.get("advisorName") or "").lower()
        venta = (c.get("stageName") or "") == vd.ETAPA_VENTA
        # 12/12: cliente viejo (de antes del reparto) que vuelve a escribir: sin asesora no sale en el filtro
        # de Yasly ni de Ximena y se queda solo en «Todas». Si tiene mensajes sin leer, se le asigna por turno.
        escribe = bool(c.get("unread")) and logichat.es_whatsapp(tel)
        if not (nuevo or aleatorio or venta or escribe):
            continue
        if ahora - estado.get("rep:" + tel, 0) < 600:
            continue   # se intentó hace poco
        estado["rep:" + tel] = ahora
        a = _elegir(convs, ahora, estado)
        if not a:
            return n
        if not enviar:
            log(f"(prueba) repartiría a {a['name']}")
            c.update(advisorId=a["id"], advisorName=a["name"])
            _TURNO.update(id=a["id"], ts=int(time.time() * 1000))
            n += 1
            continue
        st, _ = logichat.request("PATCH", f"/api/contacts/{tel}",
                                 {"advisorId": a["id"], "advisorName": a["name"], "updatedAt": int(ahora * 1000)})
        if st == 200:
            c.update(advisorId=a["id"], advisorName=a["name"])
            _TURNO.update(id=a["id"], ts=int(time.time() * 1000))
            n += 1
    if n and enviar:
        log(f"reparto: {n} chat(s) asignados")
    for k in [k for k in estado if k.startswith("rep:") and ahora - estado[k] > 86400]:
        del estado[k]
    return n
