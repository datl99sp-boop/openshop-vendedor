"""Cotizador automático: si el cliente manda N fotos después del catálogo, le cotiza N prendas.

El bot de Logichat no ve las imágenes y la venta se frena ahí. Este módulo:
  1. detecta que el cliente terminó de mandar fotos (pasó 1 minuto sin fotos nuevas),
  2. revisa que nadie le haya cotizado ya (bot o asesor) y que ningún asesor esté atendiendo,
  3. cuenta 1 prenda por foto (o usa la cantidad que el cliente escribió),
  4. envía por WhatsApp el total con la tabla de precios y pide los datos de envío para cerrar.
"""
import re
import time

import logichat
import promos

ESPERA_FOTOS_S = 60          # el cliente terminó de mandar fotos
MAX_ANTIGUEDAD_S = 6 * 3600  # no revivir chats viejos (eso lo hacen los seguimientos)
ASESOR_ACTIVO_S = 30 * 60    # si un asesor escribió hace menos de esto, no interviene
RE_PRECIO = re.compile(r"\$\s?\d{2,3}[.,]\d{3}")

NOMBRES = {"camisetas": ("camiseta", "camisetas"), "pantalonetas": ("pantaloneta", "pantalonetas")}
COMBO3 = {"camisetas": 199900, "pantalonetas": 179900}


def pesos(v):
    return "$" + f"{v:,}".replace(",", ".")


def saliente(m):
    return bool(m.get("fromAI") or m.get("fromMe"))


VALOR = ("🚚 Envío totalmente gratis a cualquier parte del país\n"
         "💵 Pagas al recibir o con el medio de pago que prefieras\n"
         "🛡️ Garantía extendida por defectos de fábrica")


def armar_mensaje(producto, talla, n, total, tiene_direccion, corto=False):
    """Devuelve la cotización en varias porciones cortas (cada una se envía como un mensaje aparte).
    corto=True (ya se le cotizó en este chat): solo el total nuevo y la confirmación, sin repetir
    envío, pagos, garantía ni ofertas (regla del dueño: no bombardear; el valor se dice una vez)."""
    uno, varios = NOMBRES[producto]
    talla_txt = f" talla {talla}" if talla else ""
    partes = []
    if n == 1:
        partes.append(f"¡Buena elección! 🔥 Tu {uno}{talla_txt} te queda en {pesos(total)}")
    else:
        partes.append(f"¡Buena elección! 🔥 Tus {n} {varios}{talla_txt} quedan en el combo "
                      f"{promos.NOMBRES_COMBO.get(n, '')}: {pesos(total)} ({pesos(round(total / n))} c/u)")
    if corto:
        partes[0] = partes[0].replace("¡Buena elección! 🔥 ", "¡Listo! ")
    else:
        partes.append(VALOR)
    if corto:
        pass
    elif n == 1:
        partes.append(f"Dato: con el Trío ⭐ te quedan en {pesos(round(COMBO3[producto] / 3))} c/u 😉")
    elif n == 2:
        partes.append(f"Por solo {pesos(COMBO3[producto] - total)} más te llevas la tercera y pasas al Trío ⭐ 😉")
    cruzada = promos.oferta_cruzada(producto, n)
    if cruzada and n >= 3 and not corto:
        otro, valor = cruzada
        partes.append(f"🎁 Y por tu compra, puedes sumar una {otro[:-1]} por solo {pesos(valor)}. "
                      f"¿Te comparto el catálogo de {otro}? Dime tu talla 😉")
    # No se piden datos hasta que el cliente confirme qué lleva (producto, diseños, cantidad y talla).
    las = "las" if n > 1 else "la"
    if not talla:
        partes.append(f"¿En qué talla {las} quieres? 😊")
    elif tiene_direccion:
        partes.append(f"¿Confirmamos {'estas ' + str(n) if n > 1 else 'esta'}? Si me dices que sí, reviso disponibilidad en bodega y te confirmo 🙌")
    else:
        partes.append(f"¿Confirmamos {'estas ' + str(n) if n > 1 else 'esta'} en talla {talla}? Si me dices que sí, seguimos con tu envío 🙌")
    return partes


def mensaje_mayor(producto, talla, n, total, tiene_direccion):
    _, varios = NOMBRES[producto]
    unidad = promos.MAYOR[producto]
    otro = promos.OTRO[producto]
    lineas = [f"¡Excelente! 🔥 Con {n} {varios} ya entras a precio por mayor: {pesos(unidad)} c/u → {pesos(total)}",
              "🛡️ Garantía extendida por defectos de fábrica y todos los medios de pago",
              f"Puedes combinar diseños y tallas. Y si mezclas con {otro} (mínimo 8 prendas entre las dos), "
              f"las {otro} te quedan a {pesos(promos.MAYOR[otro])} c/u. Es una muy buena inversión para emprender "
              "o para surtir a toda la familia ahorrando 💼",
              "Mándame cuántas quieres de cada talla (por ejemplo: 3 M, 3 L, 2 XL) para dejar tu pedido listo."]
    if not tiene_direccion:
        lineas.append("Y pásame: Nombre completo, Teléfono, Dirección (con barrio), Ciudad y Cédula (opcional; obligatoria "
                      "si lo recoges en la oficina de la transportadora), y te confirmo el envío y la forma de pago 🙌")
    return lineas


RE_SISTEMA = re.compile(r"^(¡Hola! Soy (Diego|Yasly|Ximena), de OpenShop|🔥 ¡ARMA TU COMBO|Aquí tienes el catálogo de|Aquí tienes los catálogos|Diseño \d+|¡Buena elección|Te corrijo 🙏|¡Listo! Tus? |¡Claro! 📸|¿Cuáles te gustan|¡Hola! 👋 Te escribimos|"
                        r"¡Hola! 👋 Quedó pendiente|¡Excelente! 🔥 Con \d+|¡Hola! 👋 Te escribo de Open shop|"
                        r"🚚 Envío totalmente gratis|🎁 Y por tu compra|Para enviárte|Dato: con el Trío|Por solo \$|"
                        r"🛡️ Garantía extendida|🎁 Ya que tu pedido|¡Gracias! 🙌 Para despacharte|¿Pudiste ver los diseños|¿Te cargó bien el catálogo|Hola de nuevo 👋|¿Seguimos con tu pedido|Tu selección sigue aquí|Tu pedido completo:|La sumo a tu|Las sumo a tu|Listo, voy a revisar disponibilidad|Y pásame: Nombre|¿Confirmamos esta|¿En qué talla l)")


def es_del_sistema(m):
    """Mensajes enviados por este sistema (no por una persona)."""
    return bool(RE_SISTEMA.match(m.get("text") or "")) or (m.get("type") == "image" and m.get("fromMe")
                                                            and re.match(r"Diseño \d+", m.get("text") or ""))


def ya_cotizado(msgs, horas=24):
    """¿El sistema ya le mandó una cotización completa en este chat en las últimas horas?"""
    limite = (time.time() - horas * 3600) * 1000
    return any(saliente(m) and (m.get("ts") or 0) > limite and re.match(r"¡Buena elección! 🔥 Tus? ", m.get("text") or "")
               for m in msgs)


def _sin_reenvios(fotos):
    """Agrupa las fotos en tandas (más de 25 s entre una y otra = tanda nueva). Si el cliente reenvía una
    tanda del mismo tamaño que la anterior (porque le volvieron a mandar el catálogo o preguntaron de nuevo),
    se cuenta una sola vez."""
    tandas, actual = [], [fotos[0]]
    for f in fotos[1:]:
        if (f.get("ts") or 0) - (actual[-1].get("ts") or 0) > 25_000:
            tandas.append(actual)
            actual = [f]
        else:
            actual.append(f)
    tandas.append(actual)
    unicas = [tandas[0]]
    for t in tandas[1:]:
        if len(t) != len(unicas[-1]):
            unicas.append(t)
        else:
            unicas[-1] = t   # reenvío: se queda con la última tanda
    return [f for t in unicas for f in t]


def evaluar(tel, contacto, msgs, estado, catalogos, precios, cantidad_escrita, re_direccion, ahora=None):
    """Devuelve (texto, clave_estado) si hay que cotizar, o (None, motivo)."""
    ahora = ahora or time.time()
    if not logichat.es_whatsapp(tel):
        return None, "canal no WhatsApp"
    if contacto.get("iaDisabled"):
        return None, "IA apagada (lo atiende una persona)"
    vit = estado.get("vitn:" + tel)
    if vit:
        import vitrina
        despues_vit = [m for m in msgs if (m.get("ts") or 0) > vit["ts"] and not saliente(m)]
        texto_v = " ".join((m.get("text") or m.get("transcription") or "") for m in despues_vit)
        nums = vitrina.numeros_elegidos(texto_v, len(vit["refs"]))
        clave_v = f"cotv:{tel}:{vit['ts']}"
        if nums and not estado.get(clave_v) and not any(
                saliente(m) and RE_PRECIO.search(m.get("text") or "") and (m.get("ts") or 0) > vit["ts"] for m in msgs):
            n = len(nums)
            total = promos.precio_total(n if vit["producto"] == "camisetas" else 0,
                                        n if vit["producto"] == "pantalonetas" else 0)
            if total:
                tiene_dir = any(re_direccion.search(m.get("text") or "") and re.search(r"\d", m.get("text") or "")
                                for m in msgs if not saliente(m))
                estado[clave_v] = 1
                return armar_mensaje(vit["producto"], "", n, total, tiene_dir, ya_cotizado(msgs)), clave_v
    i_cat, producto, talla = -1, "", ""
    for i, m in enumerate(msgs):
        if saliente(m):
            for fid in re.findall(r"folders/([\w-]+)", m.get("text") or ""):
                if fid in catalogos:
                    producto, t = catalogos[fid]
                    talla = t or talla
                    i_cat = i
    if i_cat < 0 or not producto:
        return None, "sin catálogo enviado"
    confirmacion = _talla_despues_de_cotizar(tel, msgs, estado, producto, re_direccion)
    if confirmacion[0]:
        return confirmacion
    # La selección actual empieza en el PRIMER catálogo enviado después de la última cotización
    # (el bot a veces reenvía el catálogo después de que el cliente ya mandó sus fotos).
    i_ultima_cot = max((i for i, m in enumerate(msgs) if saliente(m) and re.search(
        r"(¡Buena elección|¡Listo! Tus? |te queda[n]? en|qued[oó] registrad)", m.get("text") or "")), default=-1)
    i_inicio = next((i for i, m in enumerate(msgs) if i > i_ultima_cot and saliente(m)
                     and re.search(r"folders/([\w-]+)", m.get("text") or "")), i_cat)
    despues = msgs[min(i_inicio, i_cat) + 1:]
    fotos = [m for m in despues if m.get("type") == "image" and not saliente(m)]
    if not fotos:
        return None, "sin fotos"
    fotos = _sin_reenvios(fotos)
    ultima = fotos[-1]
    t_ultima = (ultima.get("ts") or 0) / 1000
    if ahora - t_ultima < ESPERA_FOTOS_S:
        return None, "todavía mandando fotos"
    if ahora - t_ultima > MAX_ANTIGUEDAD_S:
        return None, "fotos viejas"
    clave = f"cot:{tel}"
    if estado.get(clave) == ultima.get("ts"):
        return None, "ya cotizado"
    i_ult = msgs.index(ultima)
    # 10/12: con el pedido ya registrado o el chat asignado a la asesora, el sistema no vuelve a cotizar
    # (chat …4042: tras registrar 7 pantalonetas llegó «Te corrijo 🙏 Tus 4 pantalonetas…»).
    if any(re.search(r"pedido qued[oó] registrad|^asignado a:", (m.get("text") or "").strip(), re.I)
           for m in msgs[i_ult + 1:]):
        return None, "pedido registrado o asignado a la asesora"
    if any(m.get("fromMe") and not m.get("fromAI") and not es_del_sistema(m)
           and (ahora - (m.get("ts") or 0) / 1000 < ASESOR_ACTIVO_S or (m.get("ts") or 0) > (ultima.get("ts") or 0))
           for m in msgs):   # un asesor escribió hace poco o después de las fotos: él atiende
        return None, "asesor atendiendo"
    texto_cliente = " ".join((m.get("text") or m.get("transcription") or "") for m in despues if not saliente(m))
    escrita = cantidad_escrita(texto_cliente)
    n = len(fotos) if (escrita > len(fotos) * 2 and escrita < 12) else (escrita or len(fotos))
    total = promos.precio_total(n if producto == "camisetas" else 0, n if producto == "pantalonetas" else 0)
    pedido_prev = adicional(msgs, i_ult, producto)
    partes_adic = None
    if pedido_prev:
        partes_adic, extra = mensaje_adicional(producto, talla, n, pedido_prev)
        if partes_adic:
            total = extra
    if not total or n > 60:
        return None, f"{n} prendas: cotización especial"
    # Si un asesor (persona) ya escribió después de las fotos, él lleva la venta: no se interviene.
    if any(m.get("fromMe") and not m.get("fromAI") and not es_del_sistema(m) for m in msgs[i_ult + 1:]):
        return None, "lo atiende un asesor"
    # Ya le cotizaron si después de las fotos alguien le dio ESE total, escrito como sea (159.900 / 159,900 / 159900).
    cifras = str(total)
    if any(saliente(m) and cifras in re.sub(r"[^\d]", "", m.get("text") or "")
           and "¿cuánt" not in (m.get("text") or "").lower() for m in msgs[i_ult + 1:]):
        return None, "ya le cotizaron"
    tiene_dir = any(re_direccion.search(m.get("text") or "") and re.search(r"\d", m.get("text") or "")
                    for m in msgs if not saliente(m))
    partes = partes_adic or armar_mensaje(producto, talla, n, total, tiene_dir, ya_cotizado(msgs))
    # Si el bot ya le dio OTRO total después de las fotos (contó mal), se corrige claro para no confundir.
    if any(m.get("fromAI") and RE_PRECIO.search(m.get("text") or "") for m in msgs[i_ult + 1:]):
        partes[0] = "Te corrijo 🙏 " + partes[0].replace("¡Buena elección! 🔥 ", "").replace("¡Listo! ", "")
    return partes, clave


RE_OFERTA_ADIC = re.compile(r"🎁 (?:Ya que tu pedido quedó listo, puedes sumarle|Y por tu compra, puedes sumar) una (camiseta|pantaloneta)", re.I)
RE_RESUMEN = re.compile(r"pedido qued[oó] registrado", re.I)


def adicional(msgs, i_desde, producto):
    """Venta adicional después de comprar: si le ofrecimos sumar una prenda del otro producto y ahora escoge
    de ESE producto, devuelve el pedido anterior {'pantalonetas': 3}. Si no aplica, None."""
    import postventa
    i_of = max((i for i, m in enumerate(msgs[:i_desde + 1]) if saliente(m) and RE_OFERTA_ADIC.search(m.get("text") or "")),
               default=-1)
    if i_of < 0 or not (RE_OFERTA_ADIC.search(msgs[i_of].get("text") or "").group(1).lower() + "s") == producto:
        return None
    res = next((m for m in reversed(msgs[:i_of + 1]) if saliente(m) and RE_RESUMEN.search(m.get("text") or "")), None)
    if not res:
        return None
    pedido = postventa.pedido_del_resumen(res.get("text") or "")
    return pedido if len(pedido) == 1 and producto not in pedido else None


def mensaje_adicional(producto, talla, n, pedido):
    """Precio de la(s) prenda(s) adicional(es) = total del pedido completo − lo que ya compró."""
    antes = promos.precio_total(pedido.get("camisetas", 0), pedido.get("pantalonetas", 0))
    nuevo = dict(pedido)
    nuevo[producto] = nuevo.get(producto, 0) + n
    total = promos.precio_total(nuevo.get("camisetas", 0), nuevo.get("pantalonetas", 0))
    if not antes or not total:
        return None, 0
    extra = total - antes
    uno, varios = NOMBRES[producto]
    talla_txt = f" talla {talla}" if talla else ""
    previo = " + ".join(f"{k} {NOMBRES[p][0] if k == 1 else NOMBRES[p][1]}" for p, k in pedido.items())
    suma = f"{n} {uno if n == 1 else varios}"
    partes = [(f"¡Buena elección! 🔥 Tu {uno}{talla_txt} te queda en {pesos(extra)} como adicional 🎁" if n == 1 else
               f"¡Buena elección! 🔥 Tus {n} {varios}{talla_txt} quedan en {pesos(extra)} como adicional 🎁"),
              f"Tu pedido completo: {previo} + {suma} = {pesos(total)}, con envío gratis ✅"]
    las = "las" if n > 1 else "la"
    partes.append(f"¿En qué talla {las} quieres? 😊" if not talla else
                  f"¿{'Las' if n > 1 else 'La'} sumo a tu pedido con los mismos datos de envío? 🙌")
    return partes, extra


RE_PREGUNTA_TALLA = re.compile(r"¿En qué talla l(as|a) quieres\?")
RE_COTIZ_SIS = re.compile(r"(?:¡Buena elección! 🔥 |¡Listo! |Te corrijo 🙏 )Tus? (\d+ )?(\w+)(?: talla \w+)? "
                          r"(?:quedan|te queda)[^$]*(\$[\d.]+)")


def _talla_despues_de_cotizar(tel, msgs, estado, producto, re_direccion):
    """El sistema cotizó y preguntó «¿En qué talla las quieres?». Si el cliente responde la talla («todas 2XL»),
    se le confirma de una vez la MISMA cotización con su talla y se piden los datos (caso 04/12: el bot le
    mandaba la carpeta otra vez y el cliente tenía que reenviar las fotos)."""
    import vitrina
    i_preg = max((i for i, m in enumerate(msgs) if saliente(m) and RE_PREGUNTA_TALLA.search(m.get("text") or "")),
                 default=-1)
    if i_preg < 0:
        return None, "ya cotizado"
    cot = next((RE_COTIZ_SIS.search(m.get("text") or "") for m in reversed(msgs[:i_preg + 1])
                if saliente(m) and RE_COTIZ_SIS.search(m.get("text") or "")), None)
    resp = next(((i, m) for i, m in enumerate(msgs) if i > i_preg and not saliente(m)
                 and vitrina.talla_en_texto(m.get("text") or m.get("transcription") or "", producto)), None)
    if not cot or not resp:
        return None, "ya cotizado"
    i_resp, m_resp = resp
    clave = f"cott:{tel}:{m_resp.get('ts')}"
    if estado.get(clave):
        return None, "talla ya confirmada"
    if any(saliente(m) and RE_PRECIO.search(m.get("text") or "") for m in msgs[i_resp + 1:]):
        return None, "ya le confirmaron el total"
    if time.time() - (m_resp.get("ts") or 0) / 1000 > MAX_ANTIGUEDAD_S:
        return None, "respuesta vieja"
    talla = vitrina.talla_en_texto(m_resp.get("text") or m_resp.get("transcription") or "", producto)
    n = int((cot.group(1) or "1").strip())
    uno, varios = NOMBRES[producto]
    que = f"Tus {n} {varios}" if n > 1 else f"Tu {uno}"
    queda = "quedan" if n > 1 else "queda"
    estado[clave] = 1
    tiene_dir = any(re_direccion.search(m.get("text") or "") and re.search(r"\d", m.get("text") or "")
                    for m in msgs if not saliente(m))
    if any(saliente(m) and RE_RESUMEN.search(m.get("text") or "") for m in msgs[:i_preg]):
        return [f"¡Listo! {que} talla {talla} {queda} en {cot.group(3)} como adicional ✅",
                f"{'Las' if n > 1 else 'La'} sumo a tu pedido con los mismos datos de envío 🙌"], clave
    if tiene_dir:
        return [f"¡Listo! {que} talla {talla} {queda} en {cot.group(3)} ✅",
                "Listo, voy a revisar disponibilidad en bodega y te confirmo 🙌"], clave
    return [f"¡Listo! {que} talla {talla} {queda} en {cot.group(3)} ✅",
            "Y pásame: Nombre completo, teléfono, dirección con barrio y ciudad para enviártelas 🚚 La cédula es opcional, pero si lo recoges en la oficina de la transportadora sí la necesito: allá entregan con cédula."], clave


def enviar(tel, texto, contacto):
    """Envía por WhatsApp (una o varias porciones cortas) y, si Logichat apagara la IA del chat, la vuelve a encender."""
    partes = texto if isinstance(texto, list) else [texto]
    ok, st = True, 200
    for i, parte in enumerate(partes):
        st, r = logichat.request("POST", f"/cliente/meta/send/{tel}", {"to": tel, "text": parte})
        ok = ok and st == 200 and isinstance(r, dict) and r.get("ok", True) and not r.get("windowClosed")
        if not ok:
            break
        if i < len(partes) - 1:
            time.sleep(1.5)
    if ok and not contacto.get("iaDisabled"):
        _, data = logichat.request("GET", "/cliente/data")
        ahora_c = (data.get("crm_contacts", {}) if isinstance(data, dict) else {}).get(tel, {})
        if ahora_c.get("iaDisabled"):
            logichat.request("POST", "/cliente/contact-ia", {"contactId": tel, "iaDisabled": False})
    return ok, st
