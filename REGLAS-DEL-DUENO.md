# 🔒 PRECIOS BLINDADOS (dueño, 12/12/2026) — NO CAMBIAR sin orden expresa del dueño
«Esos son los precios correctos… ya no los confunda, téngalos blindados; hasta que yo no le diga corrige,
literalmente no los corrija.»
- CAMISETAS: 1 $109.900 · 2 $159.900 · 3 $199.900 · 4 $249.900 · 5 $289.900 · 6 $339.900 (desde 21/12)
- PANTALONETAS (actualizadas por orden del dueño el 16/12, vigentes desde 13/12): 1 $99.900 · 2 $139.900 ·
  3 $179.900 ⭐ · 4 $219.900 · 5 $259.900 · 6 $299.900  (antes: 89.900/129.900/159.900/199.900/239.900/279.900)
- Fuente única en el código: `precios_fijos.py`. Al arrancar, el sistema compara todas las tablas (vendedor, promos,
  cotizador) con esta; si alguna no cuadra, la vuelta se detiene sin escribirle a nadie.
- Los mensajes oficiales del dueño (camisetas «🔥 ¡ARMA TU COMBO…» y pantalonetas «¡Hola! Soy Diego…») llevan estos
  precios y no se reescriben.

# Reglas del dueño para el vendedor de OpenShop

Cada corrección que da el dueño se guarda aquí **y** se aplica en el prompt del Agente IA de Logichat
(«Reglas de oro» al inicio + Bloques 15 a 25 al final). Este archivo es la memoria permanente: si algo
se pierde en el prompt, se reconstruye desde aquí. Nunca se borra una regla: se agrega o se ajusta.

## Productos y precios
- Camisetas algodón peruano 220 g (M, L, XL, XXL; quien usa S → M): 1 $109.900 · 2 $159.900 · 3 $199.900 · 4 $249.900 · 5 $289.900 · 6 $339.900 (desde 21/12).
- Pantalonetas playeras (S, M, L, XL, XXL; jean 30=S 32=M 34=L 36=XL 38=XXL): 1 $89.900 · 2 $129.900 · 3 $159.900 · 4 $199.900 · 5 $239.900 · 6 $279.900.
- Nombres de combos: 1 Individual · 2 Dúo · 3 Trío ⭐ Mejor opción · 4 Pack Ahorro · 5 Pack Súper Ahorro · 6 Pack Máximo Ahorro.
- Promo mixta (hasta 6 prendas): la colección con más prendas paga su combo; cada prenda de la otra se cobra al PRECIO POR UNIDAD del paquete que completa en su propia tabla. Ej.: 3 pantalonetas + 1 camiseta = $159.900 + $57.475 (unidad del paquete de 4 camisetas) = $217.375; 4 camisetas + 1 pantaloneta = $229.900 + $47.980 (unidad del paquete de 5 pantalonetas) = $277.880.
- Venta cruzada: con prendas elegidas de una colección, ofrecer UNA prenda de la otra al precio por unidad del paquete que completa (3 pantalonetas → camiseta a $57.475; 4 camisetas → pantaloneta a $47.980), ofreciendo el catálogo y preguntando su talla en esa colección (nunca «¿Te la agrego?» sin que haya visto diseños).
- Si el cliente cambia su selección (manda más fotos) después de una cotización, la nueva cotización es corta: solo el total nuevo y «¿Confirmamos…?», sin repetir envío, pagos, garantía ni ofertas.
- Nunca se envía «Tu pedido quedó registrado» con espacios [nombre], [cédula]…: el resumen solo va con los datos reales; si falta uno, se pide solo ese.
- El cotizador no interviene si un asesor ya escribió en el chat después de las fotos (aunque haya sido hace más de 30 min).
- Mayorista inmediato: «para negocio», «revender», «surtir», «docena», «emprender» → precios por mayor + mínimos + catálogos de los dos productos + aclarar que esta línea es especializada en camisetas/pantalonetas + SIEMPRE la línea mayorista (https://wa.me/573153214048) y el grupo de difusión (https://chat.whatsapp.com/JZ4r3Y3oqQ41QfHYAbtaxv) para otros productos.
- Por mayor: solo camisetas desde 7 → $45.000 c/u; solo pantalonetas desde 7 → $38.000 c/u; mezclado mínimo 8 prendas. Mezclado de 7 = invitar a sumar 1. Atender al mayorista en el mismo chat; la línea mayorista es opcional. Envío y pago de pedidos por mayor: los confirma el asesor.
- Envío gratis a toda Colombia, pago al recibir; transferencia con 5 % de descuento; también Addi, Sistecrédito y link de pago.
- Tienda web 24/7 para todo lo demás: https://openshopcol.com (polos, jeans, camisas, bermudas, gorras, SALE).

- Despacho desde Bucaramanga. Ciudades principales (incl. Villavicencio): 2 a 3 días hábiles; municipios/lejanos: 2 a 6 días hábiles. Estimados, la guía se envía por el chat.
- Origen: TODO es importado del Perú (camisetas en algodón peruano y pantalonetas del Perú). Nunca «nacional».

## Cómo atiende
- Horma: Regular Fit, corte cómodo y caída genial → el cliente pide su talla real. Nunca «ajustada al cuerpo». Respuesta corta.
- Todo precio va con su valor: envío totalmente gratis a cualquier parte del país, pago al recibir o cualquier medio de pago, garantía extendida por defectos de fábrica. Ese valor se dice **una vez** en la conversación, no en cada mensaje.
- **Conversación fluida y tranquila**: a cada pregunta, 1 o 2 líneas directas como una persona por WhatsApp; sin listas ni viñetas; sin pegar toda la información; máximo un emoji; nada de urgencia ni mayúsculas; varias preguntas juntas se responden en orden y corto.
- Mensajes cortos y naturales (máx. 3 líneas, una idea por mensaje), nunca párrafos; la información larga se da por partes preguntando si quiere más. Datos primero, medio de pago después, luego el resumen. El cotizador envía su respuesta en 3–4 mensajes cortos.
- El saludo viejo «Bienvenido a Open shop ¿En qué podemos ayudarte hoy?» ya no se usa (se quitó de la sección 2 del prompt).
- Saludo cálido una sola vez, vendiendo a la mente (beneficio concreto), nunca «bienvenido a la casa» ni «¿En qué podemos ayudarte?» si el cliente ya pidió algo o el chat ya existía.
- Primer mensaje: catálogo + promo + pregunta de talla, en 4 líneas cortas («¡Hola! 👋 Mira todas las pantalonetas aquí 👇 / enlace / 🔥 3 por $159.900, con envío gratis y pagas al recibir / ¿Qué talla de jean usas? 😉»). El saludo largo de 10 líneas se quitó (era demasiada información).
- Catálogo del producto que pidió el CLIENTE (sus palabras o el anuncio), nunca guiarse por nuestras promociones; si no está claro, preguntar.
- Respuesta corta a una promoción («¿cuáles son?», «sí», «dale») = enviar el catálogo de inmediato.
- Fotos: SEGUNDA OPCIÓN. El bot nunca ofrece fotos por su cuenta (lo normal: catálogo + captura). Solo si pide fotos o el link no abre, preguntar talla; el sistema envía TODAS las fotos de su talla desde el Drive del día, numeradas. El bot nunca escribe listas «Diseño 1, 2…», nunca dice «ya tengo tus fotos» si no las hay, nunca pide hashtags.
- **Video y videollamada: siempre SÍ** (Bloque 27). Si pide video: que escoja sus prendas y mande captura; se las separamos, le confirmamos y le grabamos el video de esas mismas para que vea que todo esté a su gusto y con la calidad que espera. También se puede programar una videollamada para ver las prendas en tiempo real. Nunca «no puedo garantizar un video»; no prometer hora exacta. El sistema deja nota «🎥 PIDIÓ VIDEO/VIDEOLLAMADA» y la etiqueta «👀 Por revisar» para que el asesor lo haga.
- Cuando pide fotos (de su talla, por ejemplo L) se le mandan TODAS las fotos de esa talla del Drive del día, numeradas, sea camiseta o pantaloneta (el dueño lo recordó el 2/12). Se reconocen muchas formas: «mándeme las fotos», «quiero las fotos», «envíame imágenes», «mándamelas por aquí», «no tengo Drive», «tiene fotos de las L?». «Te mando fotos» o «ya te envié las fotos» = el cliente es el que manda.
- Mensajes enredados («Man de mefoto») se interpretan por intención.
- Si el cliente ya eligió («me gustaron estas», «esta me gustó», fotos, «la verde y la azul»), NUNCA se reenvía el catálogo ni se pregunta «¿cuántas?»: «esta/esa» = 1, «estas/esas» = las fotos enviadas. El bot dice «¡Buena elección! 🔥 Ya te confirmo el total» y el sistema cotiza.
- Calidad «1.1», «AAA», «réplica», «¿originales?»: es pregunta de calidad → «tipo original», importado del Perú, algodón peruano 220 g, marquillas tejidas, detalles, garantía y cambio de talla. Nunca afirmar marca auténtica. Nunca tomar «1.1» como número de diseño.
- Marcas: no decir que no hay ni que sí; mandar la carpeta de su talla para que revise todo lo disponible.
- Tallas que no manejamos (3XL, 4XL…): decirlo con amabilidad, mostrar las reales y ofrecer la más cercana con medidas.
- Medidas: largo, ancho, «a la rodilla» → enviar la tabla de su producto y pedir que compare con una prenda suya.
- Cada mensaje termina con una pregunta o un paso hacia la compra.
- No se piden datos hasta tener SEGURO qué lleva el cliente (producto, diseños, cantidad, talla) y que lo confirme. El cotizador termina con «¿Confirmamos estas 3 en talla M?» o pregunta la talla.
- **Promo = solo camisetas estampadas** (Bloque 28): ninguna es bordada ni de textura y el logo no es bordado. Si preguntan por bordados, texturas u otras prendas → https://openshopcol.com (allí ven todo), aclarando que la promo aplica solo a las referencias del catálogo, todas estampadas.
- **Si pide jeans → página web** (Bloque 31): «jean» con número (30, 32, 34…) es talla de pantaloneta; «jean» sin número, «catálogo de jean», «tienen jeans», pantalones → quiere JEANS: se le manda https://openshopcol.com para que busque Jean allá. Nunca mandarle el catálogo de pantalonetas ni repetir un catálogo que ya rechazó.
- **Mayorista siempre: línea + grupo y luego asesoría** (Bloque 32 + corrección en sección 69): con cualquier señal mayorista (docena, por mayor, revender, negocio, 7+ prendas) el bot manda a TODOS, en el mismo mensaje, primero la línea mayorista y el grupo de novedades, y después los precios por mayor (camisetas $45.000, pantalonetas $38.000, desde 7; mezcladas desde 8) y pregunta cantidades y tallas. Nunca solo los enlaces, nunca solo los precios.
- **Aprendizajes 03/12** (Bloque 33, de la autorrevisión): primero el total y después los datos; media docena es al detal (por mayor desde 7, invitar a la 7.ª); precios con 5 % solo si eligió transferencia; no repetir la bienvenida ante un saludo; enlace de Drive pegado = pedir talla; «uno punto uno» = calidad; nunca dos mensajes seguidos.
- **Aprendizaje diario**: cada noche se descargan los chats del día (sin abrir los no leídos), `autorrevision.py` cuenta los errores y Claude agrega un bloque de aprendizajes al prompt (solo agregar, con respaldo) y anota aquí lo aprendido.
- **No repetir, no duplicar, no perder el hilo** (Bloque 34, regla del dueño 03/12): leer todos los mensajes seguidos del cliente y responderlos juntos en uno; la talla ya dicha no se vuelve a preguntar; la bienvenida con enlace general una sola vez por chat; si pregunta por el otro producto, responder solo eso; máximo 5 líneas; nunca frases internas. Límite de Logichat: responde cada mensaje por separado y no tiene «esperar unos segundos y agrupar»; pedírselo a su soporte.
- Otras prendas (manga larga, polos, jeans, buzos, gorras…): mandar https://openshopcol.com (tienda 24/7) y ofrecer el Trío.
- Cierre: Nombre, Cédula, Teléfono, Dirección (con barrio), Ciudad + medio de pago → resumen «Tu pedido quedó registrado».
- **Cierre paso a paso** (Bloque 29, pedido del dueño el 2/12: cerrar todas las ventas): con el total ya dado, nunca se vuelve atrás (ni catálogo, ni tabla, ni «¿cuántas?»).
  1. Cualquier «sí» (o datos enviados) → pedir los datos en un mensaje para llenar (Nombre, Cédula, Teléfono, Dirección con barrio, Ciudad); si falta uno, pedir solo ese.
  2. Datos completos → «¿Cómo prefieres pagar?» 1️⃣ contraentrega 2️⃣ transferencia con 5 % (valor ya calculado) 3️⃣ Addi o Sistecrédito 4️⃣ link de pago.
  3. Resumen «✅ Tu pedido quedó registrado» con datos reales. Contraentrega = venta cerrada. Transferencia/Addi/Sistecrédito/link: «En un momento te envío los datos para el pago»; el sistema deja nota «💳 ELIGIÓ PAGO POR …» y «👀 Por revisar» para que el asesor los envíe. El bot nunca inventa cuentas ni links.
- Transferencia (Bloque 30): el bot envía el total con 5 % + los datos oficiales de la cuenta que el dueño pegó al final del Bloque 30 («DATOS OFICIALES:»), tal cual, y pide foto del comprobante; el asesor verifica el pago antes de despachar. Los datos bancarios los pega el dueño en Logichat (Claude no escribe datos bancarios). Addi, Sistecrédito y link de pago los envía un asesor.
- Tono humano colombiano, cálido, sin presionar; ángulos: ahorro, cero riesgo, calidad, temporada, regalo, emprender.
- **Dejar pensar al cliente** (Bloque 26): una idea y una pregunta por mensaje; después del catálogo se espera la respuesta; el primer mensaje no lleva más que catálogo + promo + talla; nunca se piden datos a quien no ha elegido diseños («¿Pudiste ver los diseños? ¿Cuáles te gustaron?»); «lo voy a pensar» se respeta sin insistir; nunca dos mensajes seguidos del bot sin respuesta del cliente.
- Recordatorios masivos: «faltan tus datos» solo a clientes con cotización real (la promo del catálogo no cuenta como cotización).

## Qué es una venta
- Venta = el cliente mandó sus datos de envío completos (dirección + teléfono o cédula, o un mensaje con nombre/cédula/teléfono/dirección/ciudad). «La gente no manda datos privados porque sí: los manda porque ya quiere que le envíen.»
- Si el chat sigue en Conversaciones/Lead/Pedido/Perdido (por ejemplo, porque al asesor se le pasó moverlo), el sistema lo mueve solo a «GestionarPedido», con valor, asesor de pedidos y nota «💰 VENTA (datos completos)». Esa etapa ya cuenta como venta y se reporta a Meta.
- También es venta cuando el asesor o el bot repiten los datos («¿A esos mismos datos?») y el cliente responde «sí» (clientes que repiten compra).
- Para saber cuántas ventas van: contar los chats en GestionarPedido / Pagado / Despacho / Tránsito / Entregado / Liquidado del día.

## Chats no leídos
- Logichat marca un chat como leído cuando se abre por la API y no permite desmarcarlo. Por eso: el CRM no abre chats con mensajes sin leer, y si el cotizador o la vitrina abren uno, le ponen la etiqueta «👀 Por revisar» para que el asesor lo revise y la quite.

## Automatizaciones (GitHub Actions, cada minuto)
- Cotizador: N fotos después del catálogo = N prendas → total con combo, oferta cruzada, datos y pagos.
- Vitrina: todas las fotos de la talla desde Drive cuando las piden. Mientras se envían, el bot de ese chat se apaga (para que no invente listas) y se vuelve a prender al terminar. Las fotos y el CRM corren en segundo plano para que nada frene las respuestas.
- CRM: etapas Lead → Pedido (al cotizar) → GestionarPedido, etiquetas, valor y nota para el asesor.
- Despacho: al pasar a «Despacho», el pedido y sus fotos se envían al WhatsApp de bodega.
- Aviso de pago: cliente que elige transferencia, Addi, Sistecrédito o link → nota «💳» y «👀 Por revisar».
- Aviso de video: cliente que pide video o videollamada → nota y «👀 Por revisar» para el asesor.
- Venta por datos completos: chat con datos → GestionarPedido (`ventas_datos.py`).
- Ventas a Meta: cada venta confirmada se reporta a Meta (pixel «compra», API de Conversiones).
- Seguimientos de Logichat: Lead 1 h / 3 h / 20 h; Pedido 1 h / 6 h / 22 h.
- Autorrevisión: `autorrevision.py` encuentra errores del bot, el embudo y las ventas calientes sin cerrar.

## Pendientes de confirmar con el dueño
- Envío gratis y pago al recibir en pedidos por mayor.
- Códigos B/L en los nombres de las fotos del Drive (¿inventario por bodega/local?).
- **Semáforo automático del asesor (03/12)**: el asesor ya no quita etiquetas a mano. `revision.py` deja «👀 Por revisar» SOLO en chats que necesitan a una persona (datos de envío, pago, video, pide asesor/reclamo, mayorista, el bot lo pasó, cliente esperando +15 min) y la quita sola cuando el asesor escribe en el chat o tras 48 h sin movimiento. Los chats sin leer siguen siendo el aviso de Logichat. Limpieza inicial: de 554 etiquetas quedaron 50 (respaldo local en `estado/`).
- **Autorrevisión 03/12 noche**: después del Bloque 34 (48 chats): respuestas dobles 1 (antes 22 en el día), bienvenida repetida 0, datos antes del total 0, mayorista sin precios 0. Lo que queda doble es cuando el cliente manda 2–3 mensajes en segundos (límite de Logichat).
- **Fotos → cotizar a la primera (04/12, Bloque 35)**: si el sistema cotizó y preguntó «¿En qué talla las quieres?» y el cliente responde la talla («todas 2XL», «soy M»), el cotizador confirma la MISMA cotización con su talla y pide los datos (nunca otra vez la carpeta). El bot no cuenta fotos: usa el número del sistema; si el bot dio otro total, el sistema corrige con «Te corrijo 🙏». El resumen del pedido usa la última cotización del sistema.
- **Etiquetas para la asesora (04/12, reemplaza el semáforo del 03/12)**: a TODO chat donde el cliente escribe algo nuevo se le pone «👀 Por revisar» (los sin leer, sin abrirlos). La asesora la quita al revisarlo; si ella escribe en el chat se quita sola; si el cliente vuelve a escribir, vuelve. No se vence. Además se agregan solas: 🛒 Nuevo pedido, 🏠 Domicilio (Bucaramanga y área o pide domicilio), 💳 Pago, 🎥 Video, Mayorista, Cambio. El sistema nunca quita esas.
- **Domiciliario/transportadora (Bloque 36)**: no venderle; avisar al asesor.
- **Logichat: todo para Yasly (04/12)**: Yasly es la única asesora que atiende y vende en Logichat; Fabián ya no (Fabián queda solo en el WhatsApp agéntico 311). Los pedidos/ventas que el sistema asigna van a Yasly (`VENDEDOR_ASESOR`, por defecto «Yasly»), el flujo «GestionarPedido» de Logichat asigna a Yasly, y los 36 chats que tenía Fabián pasaron a Yasly (respaldo local en `estado/`).

- **Venta adicional SOLO después de comprar (04/12)** (`postventa.py`): cuando el pedido quedó registrado (una sola colección), 3 min después y con el chat tranquilo (último mensaje un «gracias/ok» o nuestro), se le ofrece UNA vez la otra prenda al precio por unidad del paquete que completa (tabla de `promos.py`: 1 camiseta → pantaloneta $64.950; 3 pantalonetas → camiseta $57.475, etc.), con el catálogo y pidiendo la talla. En la cotización no cambia nada. Si la asesora tiene el chat (IA apagada) no se le escribe al cliente: se le deja la oferta en las notas del contacto. No se manda si un asesor escribió después del pedido, si el pedido mezcla productos o si ya se le ofreció.
- **Punto verde de Logichat (05/12)**: el sondeo de cada 3 min (venta adicional) no abre chats sin leer; el punto verde lo quita la asesora al abrirlo. El Bloque 37 se quitó del prompt.
- **Chats «CO.» (04/12, confirmado por el dueño 05/12)**: clientes de WhatsApp con nombre de usuario (Meta muestra «CO.1234…» en vez del número). Reciben igual que todos la cotización, las fotos y la venta adicional después de comprar (`logichat.es_whatsapp`). Si un chat da error, se salta y la ronda sigue.
- **Seguimiento de clientes calientes (05/12)** (`seguimiento.py`): los seguimientos automáticos de Logichat casi no salían (04/12: 2). Ahora el sistema manda ESOS MISMOS textos de Logichat (Lead 1 h / 3 h / 20 h; si ya escogió o se le cotizó, Pedido 1 h / 6 h / 22 h), dentro de la ventana de 24 h, de 8 a 21 h, con la IA encendida, sin asesor ni pedido registrado, nunca a chats sin leer, uno por paso y nunca si el cliente dijo que no o que luego escribe. Si se cambian o apagan en Logichat, se usa eso.
- **Talla M y Bloque 38 (05/12)**: la M sí la manejamos (la que más diseños tiene); nunca «no hay M». Bloque 38: cerrar siempre con un paso de compra, precio con transferencia solo si la piden, total antes que datos, enlace general una sola vez.
- **Malla interna (05/12, Bloque 39)**: si preguntan si las pantalonetas tienen malla o forro: sí, malla interna de soporte, transpirable, de secado rápido, cómoda y que le da mejor estructura. Solo si preguntan.
- **Bloque 40 (revisión 05/12)**: nunca «no manejamos» para S, M, L, XL, XXL/2XL (2XL = XXL; S en camisetas → la M); si no se entiende la talla, preguntar. Sin escoger no hay total ni datos («ok» tras el catálogo → pedir captura). Enlaces/reels del cliente → buscar el estilo en su talla. Audio que no llegó («Amara.org») → pedir que lo escriba, una vez. `autorrevision.py` ahora detecta «niega_talla_real».
- **Seguimiento (05/12 tarde)**: primero los chats más recientes; antes se iban primero a los de ayer y los de 1 h y 3 h de hoy no salían.
- **Datos por partes (06/12, Bloque 41 + `datos_pendientes.py`)**: Logichat no tiene ajuste para que el bot espere. Si el cliente manda solo parte de los datos, el bot responde solo «¡Recibido! 🙌». Si a los 2 min de silencio aún falta teléfono, cédula o dirección, el sistema pide solo eso, una vez. No si el bot ya los dio por completos, si hay asesor o si ya quedó registrado.
- **Venta adicional: respuesta del cliente (06/12, Bloque 42 + cotizador)**: si responde a la oferta 🎁, el bot manda el catálogo del producto OFRECIDO con el precio de la oferta (nunca la promo normal) y no pide datos otra vez. El cotizador cobra las fotos de ese producto como adicional (total del pedido completo − lo ya comprado; 3 pantalonetas + 1 camiseta → $57.475, total $217.375) y, con la talla, «la sumo a tu pedido con los mismos datos». Arreglo: los mensajes del sistema (🎁 oferta, seguimientos, «me falta») ya no se confunden con un asesor y no frenan la cotización.
- **2XL = XXL (06/12, Bloque 43 + `vitrina.talla_en_texto`)**: «2XL», «2 XL», «XX L», «doble XL», «2X» = XXL. Arreglo: «talla 2 XL» se leía como M y «las …» como S (la «s» de «las»).
- **Cédula opcional (06/12, Bloque 44)**: al pedir datos la cédula va como «(opcional)». Con dirección no se pide. Sin dirección (solo ciudad/municipio/departamento) = va a la oficina principal de la transportadora y ahí la cédula es OBLIGATORIA (entregan con cédula). Igual en cotizador, `datos_pendientes.py`, nota del CRM y el seguimiento «Pedido: faltan datos (1 h)» de Logichat (respaldo en el scratchpad de la sesión).
- **Punto verde (06/12, decisión del dueño)**: el sistema NUNCA abre un chat sin leer: ni el cotizador, ni las fotos, ni despacho, ni seguimientos. Se atiende cuando la asesora lo abre. El bot de Logichat sigue respondiendo (no quita el punto).
- **Alertas a la asesora (06/12, `alertas.py`)**: sin abrir chats, cada minuto mira la lista de Logichat y avisa por WhatsApp (desde la línea de Logichat al número del secreto ALERTA_ASESORA) «🛍️ PEDIDO NUEVO» (bot registró pedido, mandó datos, o pasó a GestionarPedido: una vez) y «❓ DUDA IMPORTANTE» (asesor, reclamo, cambio, garantía, guía, pago, cancelar). Una por chat y tipo cada 6 h. Solo sale si la asesora le escribió a la línea en las últimas 24 h. Sin el secreto, no envía nada.
- **CORRECCIÓN (06/12 noche)**: el bot de Logichat SÍ responde los chats con punto verde (en ~3 s). La lista de conversaciones de Logichat no muestra las respuestas del bot como último mensaje, por eso parecía que no contestaba. Se mantiene la regla: el sistema NUNCA abre chats sin leer. La compactación del prompt (147k → 103k) sigue aplicada; respaldo `respaldos/prompt-antes-compactar-1796595735.txt`.
- **Punto verde blindado (06/12 noche)**: `logichat.request` ya no deja abrir los mensajes de un chat con punto verde (mira la lista de Logichat de hace máx. 2 s; si está sin leer, devuelve 423 y no lo toca). Cubre todos los módulos. Antes se colaba: la lista se leía al inicio de la ronda y si el cliente escribía en esos segundos, el sistema abría el chat y le quitaba el punto. El bot de Logichat responde igual con el punto puesto.
- **Máximo 2 recordatorios (07/12, decisión del dueño)**: 24 h medidas: 745 recordatorios en 373 chats; 126 clientes con 3 seguidos sin contestar. Se apagaron en Logichat los seguimientos Lead 3 h y Pedido 6 h; quedan Lead 1 h + 20 h y Pedido 1 h + 22 h. Además `seguimiento.py` tiene tope fijo de 2 por silencio (`MAX_POR_SILENCIO`). Respaldo de las reglas en el scratchpad (`followup-antes-max2-*.json`).
- **Alertas a Yasly (07/12)**: el texto libre salía «failed» (ventana de 24 h cerrada) y se perdieron todas las del 06/12. Ahora se mandan primero con la plantilla aprobada `aviso_asesora` (utilidad), sin emojis ni comillas en los parámetros. Probado: entregada a las 13:2x.
- **Revisión 07/12 (Bloque 47)**: ya eligió → no más catálogo, dar total; cambio de cantidad → recotizar; total antes que datos; marcas → carpeta de su talla; jean 40+ → XXL con medidas; S → «te sirve la M»; bienvenida siempre con enlace; mayorista con línea y grupo; miedo a la talla → «cambio de talla si no te queda»; Yasly solo se presenta en chats nuevos; sin **. Correcciones en el sitio (del dueño): regla de oro 5 (S → M, 2XL = XXL) y plantilla de calidad «220 gramos reales».
- **Revisión 07/12 tarde (Bloque 48)**: el Bloque 47 bajó sus errores (ya eligió: 25 → 2; datos sin total 4 → 1; mayorista 8 → 1), pero subió volver a preguntar la talla ya dicha. Bloque 48: no repetir la talla; eligió + talla = total; «espera / el 13 hago el pedido» = sin afán, no vender; descuento = el combo ya es el descuento (+5 % transferencia solo al elegirla); «no cargó» = mandar fotos por el chat; nunca la misma pregunta más de 2 veces (niño = solo tallas de adulto); venta adicional de pantaloneta = carpeta de pantalonetas y «nada» = cerrar; sin bienvenida repetida; botón + mensaje = un solo mensaje; viajes = promedio por ciudad sin presionar; mayorista con línea y grupo; chat interno de avisos = no vender. Respaldo `respaldos/prompt-antes-1796694825.txt`.
- **Recordatorios respetuosos (07/12 noche, pedido del dueño)**: (1) si el cliente dice «no, gracias», «no me interesa», «dejen de escribir», etc., no le sale ningún recordatorio más y el chat pasa a «Perdido» con nota 🔕 (así los seguimientos de Logichat tampoco le escriben; la IA sigue encendida si vuelve a escribir). Antes «No, gracias.» con coma no se detectaba. (2) Nunca dos recordatorios a menos de 12 h (cuenta también los de Logichat). (3) Los textos que piden datos («Solo me faltan tus datos») solo van a quien recibió un total de verdad; quien solo mandó fotos o vio la tabla recibe los de «Lead». (4) Nada si el cliente ya mandó sus datos o el bot ya le dio el «resumen de tu pedido». (5) «¿Qué talla usas?» no sale si ya la dijo («soy L», «uso M»).
- **Compras que no llegaban a la asesora (10/12, `alertas.py`)**: de 769 chats en 36 h, 590 estaban sin leer y el sistema no los abre (punto verde), así que no veía cuando el cliente mandaba sus datos. Ahora cada minuto guarda los mensajes del cliente que salen en la vista previa de la lista y, si entre ellos están los datos de envío (dirección con número + celular o cédula, aunque lleguen en mensajes separados), pasa el chat a GestionarPedido con la asesora y nota «💰 VENTA (datos completos, chat sin leer)», sin abrirlo; luego sale el aviso 🛍️. Además, todo chat en GestionarPedido sin asesora se le asigna a la asesora (había 54, 24 del 09-10/12).
- **Bloque 49 (10/12, revisión de 80 chats)**: leer la ráfaga completa y dar una sola respuesta; primero contestar la pregunta concreta y después el guion; resumen siempre con producto, cantidad, talla y total reales (prohibido «[indica…]»); no confundir celular con cédula; fotos = selección; enlace que no abre → fotos por el chat; cliente que ya compró → sin saludo ni catálogo; «cancelar» = pagar; tallas de jean 28-40; tela de cada producto.
- **Cotizador (10/12)**: no vuelve a cotizar ni «corregir» si el pedido ya quedó registrado o el chat se asignó a la asesora (chat …4042 recibió «Te corrijo… 4 pantalonetas» tras registrar 7).
- **Carga a Logichat (10/12)**: la lista de 5.000 chats (4,5 MB) se bajaba antes de cada chat que el sistema abría, hasta 30 veces por minuto; ahora se reutiliza 15 s.
- **«¿La talla es grande o pequeña?» (11/12, Bloque 50, corrección del dueño)**: no mandar medidas; responder que son tallas reales, normales, y que la talla que usa normalmente le va a quedar súper bien; luego seguir con el pedido. Medidas solo si las pide con palabras. La regla 11 ya no trata «me quedan grandes/pequeñas» como pedido de medidas.
- **«Camisas» = camisetas (11/12, Bloque 51, corrección del dueño)**: si dice «camisas», entenderlo como camisetas: «Te entiendo por camisetas 👕» + catálogo de camisetas (de su talla si la dio) con la promo, y esperar su reacción. Tienda online solo si aclara camisa de botones, manga larga o formal. Ajustadas las reglas 18 y 67.
- **Dos asesoras: Yasly y Ximena, mitad y mitad (11/12, `alertas.repartir`)**: el flujo «asignar asesoras» de Logichat (aleatorio) dejaba los chats con «🎲 Aleatorio» pero sin asesora real (45 el 11/12). Ahora el sistema asigna cada chat nuevo, cada «Aleatorio» y cada venta sin asesora a la que lleve menos chats en las últimas 24 h, sin abrirlo. Un chat con asesora no se cambia. Los avisos 🛍️/❓ van a la asesora del chat (número de Ximena en el secreto ALERTA_ASESORA_XIMENA; sin él, le llegan a Yasly). Lista de asesoras: variable VENDEDOR_ASESORAS (por defecto «Yasly,Ximena»).
- **Turnos estrictos (11/12, corrección del dueño)**: desde ya, cada chat nuevo va por turnos: uno para Ximena, uno para Yasly, uno para Ximena… (no por carga). El turno se guarda en el estado (`turno:ultima`).
- **Recordatorios con el reparto (11/12)**: como ahora todo chat nuevo tiene asesora asignada (Yasly/Ximena), los recordatorios y el reenganche ya no lo toman como «lo atiende una persona». Solo se frenan si la asesora escribió en el chat o apagó la IA. Además, «¿Te cargó bien el catálogo?» ya no sale si nunca se le mandó el catálogo.
- **Bloque 52 (11/12, revisión de 107 chats)**: el producto no cambia solo (talla o «precio» sueltos = el producto del chat); precios solo de la tabla, sin multiplicar combos; no preguntar lo ya dicho; no inventar (todas las tallas de la tabla existen, sin citas, San Andrés 4-6 días); medidas solo si las pide, jean 40 = XXL; «te entiendo por camisetas» solo si dijo «camisa(s)»; si la asesora ya escribió, no saludar ni mandar catálogo; enlace que no abre → fotos.
- **Flujo «asignar asesoras» de Logichat (11/12)**: hace que el bot NO conteste el primer mensaje (desde las 17:47 del 11/12 solo 3 de 40 chats nuevos tuvieron respuesta). Hay que apagarlo en el panel (la API no deja cambiar flujos). El reparto uno y uno lo hace el sistema.
- **Flujos de Logichat (11/12, en el panel)**: «asignar asesoras» quedó INACTIVO (bloqueaba la primera respuesta del bot; Logichat solo ofrece «específico» o «aleatorio», no turnos). En «GestionarPedido» se desconectó el paso «Asesor: Yasly»: el flujo solo pone la etapa y cada venta se queda con la asesora del chat (si no tiene, el sistema la asigna por turnos). Respaldo de los flujos en `estado/flujos-respaldo.json`.

## 12/12 — Fotos/catálogo en chats SIN LEER
- Caso …7540: pidió las fotos, el bot dijo «ya te mando por aquí todos los diseños» y no llegó nada en 37 min.
  Causa: el chat estaba sin leer (punto verde) y el sistema nunca abre esos chats, así que la vitrina no veía el pedido
  hasta que la asesora lo abría. Con el reparto, casi todo chat nuevo queda sin leer un rato.
- Arreglo: `vitrina.evaluar_sin_leer` decide con las VISTAS PREVIAS de la lista (sin abrir): pidió fotos + producto + talla
  → manda todas las fotos de su talla. No manda si pide algo que no vendemos (suéter, buso, jean sin número, dama…),
  si ya se le mandaron en 3 h, o si la IA está apagada (asesora).
- Seguro: el primer envío va solo y luego se revisa que el chat siga sin leer; si el envío le quitara el punto verde,
  la función se apaga sola (`vitsl:off`) y queda en el registro.
- Revisión del 12/12 (269 chats leídos): 181 pidieron catálogo y 178 lo recibieron con enlace; los otros 3 fueron
  …7540 (este caso), …5471 (camisas manga larga → tienda, correcto) y …1777 (ya tenía el enlace; el bot preguntó cuál).

## 12/12 — «Pidieron el catálogo y no mandó el link: es lo más importante»
Revisión de 3 días (714 pedidos de catálogo en chats leídos; 43 sin enlace en 5 min):
- 11/12 de 17:00 a 19:30: ~25 primeros mensajes del anuncio SIN respuesta del bot (las asesoras mandaron el enlace
  15–30 min después). Causa: el flujo «asignar asesoras» de Logichat (ya INACTIVO). Hoy 12/12: 162 de 163 primeros
  mensajes respondidos.
- Mensaje del anuncio + otra cosa (audio, «¿a cómo media docena?»): el bot respondía solo lo otro, sin el enlace
  (…8562, …3598, …6393). «Catalogo» después del enlace → preguntaba cuál en vez de mandarlo (…1777).
Arreglos:
- Prompt Bloque 53: el enlace sale SIEMPRE en esa misma respuesta; nunca «¿te gustaría ver el catálogo?»; si repite
  «catálogo» se reenvía; sin producto claro → los dos enlaces. Respaldo: respaldos/prompt-antes-1797104254.txt.
- Respaldo automático `catalogo.py`: en chats leídos, si pidió el catálogo y en 2 min no salió enlace de Drive ni
  fotos, el sistema manda el enlace (pantalonetas, camisetas o los dos) con la promo de 3. No actúa si la asesora
  tiene el chat o escribió en los últimos 30 min, si pide al por mayor/dama/niños/otro producto, o si ya se le mandó
  en 3 h. En chats SIN LEER no puede saber si el bot respondió (no se abren), ahí queda el Bloque 53.

## 12/12 — Chats que se quedaban solo en «Todas»
- Yasly y Ximena miran solo su filtro. El reparto asignaba solo chats NUEVOS (desde el 11/12): un cliente viejo
  sin asesora que volvía a escribir quedaba sin dueña y solo se veía en «Todas» (12/12: 13 chats sin leer así).
- Ahora: todo chat sin asesora con mensajes sin leer se asigna por turno (uno y uno). El turno se lleva bien aunque
  se asignen varios chats viejos seguidos. Los 13 se asignaron el 12/12 (7 Yasly, 6 Ximena).

## 12/12 — Fotos del producto correcto y «Pedido» solo con selección
- Fotos: el producto lo decide primero lo que el cliente dijo en sus últimos 5 mensajes («camisetas blancas»);
  un mensaje del bot con los DOS catálogos ya no cuenta como elección (…7584 pidió camisetas y le llegaron 69 fotos
  de pantalonetas).
- Etapa «Pedido»: una pregunta de precio («¿si pido 3 en qué precio quedan?», «¿cuánto valen 4?», «a cómo la media
  docena») ya no cuenta como selección, y que el bot cotice no basta. Antes eso pasaba el chat a «Pedido» y a la hora
  le llegaba «¿Seguimos con tu pedido? Solo me faltan tus datos» sin haber escogido nada (…8910). Si dice «quiero 3»,
  «dame 3», «me llevo…», sí cuenta.

## 12/12 — Cliente de talla grande (…2476, Efrain)
- Dijo cintura 144 cm alrededor, 120 kg, 1,74 m; el bot le recomendó M, luego S, luego XL. Prompt Bloque 54: vuelta de
  cintura ≈ ancho × 2 (XXL ≈ 78 cm), nunca bajar de talla a quien dice ser grande, decir con honestidad que XXL es la
  más grande y puede quedar justa, sostener la talla recomendada. Respaldo: respaldos/prompt-antes-1797108820.txt.
- El chat se abría bien por la API (15 mensajes, 8 KB): el bloqueo era del panel. Se abrió a pedido del dueño
  (se le quitó el punto verde).

## 12/12 — Ropa de dama (decisión del dueño)
- «De damas sí vendemos, pero solamente unas camisetas largas. Cuando preguntan ropa de dama, toca dejar que el
  asesor responda.»
- Prompt Bloque 55: el bot dice una sola vez «¡Sí! 🙌 Para dama manejamos unas camisetas largas. Ya le paso tu mensaje
  a una asesora…» y no da precios, tallas, modelos, tienda en línea ni catálogo de hombre. Se corrigió en su sitio la
  excepción del Bloque 53 que mandaba dama a la tienda. Respaldos: prompt-antes-1797108895 / 1797108899.
- Sistema: si la vista previa del cliente dice dama/mujer/para mi esposa/novia/hija…, sale el aviso «DUDA IMPORTANTE»
  a la asesora del chat (plantilla aviso_asesora), también en chats sin leer. El respaldo del catálogo y la vitrina
  no actúan en esos casos.

## 12/12 — Precios: camisetas ≠ pantalonetas
Revisión de ~1.900 precios dados por el bot (5 días). Casi todos bien; errores reales:
- Precio con descuento de transferencia puesto como «pago al recibir» (…7959, …8769: 5 camisetas $256.405 en vez
  de $269.900). Cantidad corrida (…8001: 3 camisetas $229.900; total de 6 en $419.800). 1 pantaloneta registrada en
  $159.900 (…2301, debía $89.900). Mezcla con totales que cambiaban en cada mensaje (…5387).
- Cambio de producto: en chats de pantalonetas, a «¿qué precio tienen?» o «a cómo es» respondía la tabla de
  camisetas (…8400, …3695); cuando la asesora mandó solo el enlace de pantalonetas y el cliente dijo «L» o saludó,
  el bot mandó el catálogo de camisetas (…7577, …6489). Al revés en …5516.
Arreglos:
- Prompt Bloque 56: identificar el producto (anuncio, enlace enviado aunque sea de la asesora, palabras del cliente)
  antes de dar precio; tabla de ese producto; no cambiar de producto por una talla o un saludo; cantidad exacta;
  contraentrega = tabla, 5 % solo con transferencia. Respaldo: respaldos/prompt-antes-1797117624.txt.
- Sistema `revisar_precio.py`: cuando el bot registra un pedido de un solo producto (1–6 prendas) con un valor que no
  es el de la tabla, deja nota «⚠️ REVISAR PRECIO… corregir antes de despachar» y «👀 Por revisar». No le escribe al
  cliente. Con los datos de la semana habría marcado …7959, …8769 y …2301.

## 12/12 — Mensaje oficial de pantalonetas (texto del dueño)
- El dueño mandó el texto «¡Hola! Soy Diego, de OpenShop 👋🩳 … 1 por $89.900 … 6 por $279.900 … videollamada…».
- Prompt Bloque 57: en chats de pantalonetas, ese mensaje exacto es la bienvenida (una vez) y la respuesta a
  «¿precios?»; si ya se mandó, solo la tabla. Reemplaza el formato del Bloque 16/sección 101 solo para pantalonetas.
  Respaldo: respaldos/prompt-antes-1797117806.txt.
- El respaldo del catálogo (`catalogo.py`) manda ese mismo texto en pantalonetas.
- Pendiente con el dueño: el bot se presenta como «Yasly» en el resto (sección 801); este texto dice «Diego».

## 12/12 — Mensaje oficial de camisetas y precios sin errores
- El dueño mandó «🔥 ¡ARMA TU COMBO DE CAMISETAS PREMIUM! … 1 por $99.900 … 6 por $309.900 … 5% transferencia …
  catálogo general (1ZLjxdO…)». Prompt Bloque 58: ese texto exacto es la bienvenida en camisetas y la respuesta a
  «¿precios?»; más una REGLA FINAL DE PRECIOS con las dos tablas y el paso a paso (qué producto, cuántas, esa tabla).
  Respaldo: respaldos/prompt-antes-1797117902.txt. Ojo: el enlace es el catálogo GENERAL (camisas, jeans, tenis,
  gorras, camisetas…), así lo pidió el dueño.
- `catalogo.py` manda ese mismo texto en camisetas; 1ZLjxdO… cuenta como chat de camisetas en el sistema.
- Corrección en vivo (`revisar_precio.corregir`): si el bot escribe «N camisetas/pantalonetas … $X» con X fuera de la
  tabla (un producto, 1–6, sin transferencia/mayor/mezcla), el sistema manda enseguida «Te corrijo 🙏 N … te quedan en
  $Y, con envío gratis y pagas al recibir». Repasado con 2.607 mensajes del bot de la semana: habría corregido 6, los 6
  errores reales, y ningún precio bueno. Solo en chats leídos (los sin leer no se abren).

## 14/12 — Nombre en el saludo: el de la asesora, nunca «Diego»
- El dueño: «se llama según la asesora: hola, Ximena, o hola, Yasly». El mensaje oficial de pantalonetas ya no dice
  «Soy Diego»: `catalogo.pantalonetas(contacto)` pone Yasly o Ximena según la asesora del chat (Yasly si no hay).
- Prompt: «Soy Diego» → «Soy Yasly» + Bloque 59 (firmar como la asesora del chat si ya escribió). Respaldo:
  respaldos/prompt-antes-1797279519.txt.
- 14/12 11:22–15:00: el robot se calló porque se acabó el crédito de OpenAI (~US$2/día). El dueño recargó y activó
  la recarga automática (cuando baja de US$5, recarga hasta US$11).

## 14/12 — Alerta de «robot caído»
- Pedido del dueño tras la caída de 11:22–15:00. `robot_vivo.py` revisa cada 10 min: (1) una prueba corta a la IA de
  Logichat; (2) en chats LEÍDOS de los últimos 40 min, clientes sin respuesta del robot en 90 s (≥3 y ninguno
  contestado = caída). Manda la plantilla aviso_asesora («ROBOT CAÍDO») a ALERTA_DUENO (si falta, a ALERTA_ASESORA),
  máximo 1 por hora, y «ROBOT ACTIVO» cuando vuelve. Repasado con el 14/12: avisaba a las 12:40 y al volver a las 15:10.

## 16/12 — Todos los avisos a UN solo número + aviso inmediato al llegar los datos
- Dueño: «es solamente este número: ventas y preguntas difíciles; cuando el robot detecte que alguien manda los datos,
  de una vez que le mande». Secreto ALERTA_UNICO (número fuera del repo): si existe, todas las alertas (pedido, duda,
  venta, robot caído) van solo ahí, sin importar la asesora del chat.
- `alertas.avisar_datos`: apenas se detectan los datos de envío (chat leído o sin leer) sale la alerta «PEDIDO NUEVO ·
  VENTA: mandó sus datos de envío ($valor)», sin esperar otra ronda; la ronda normal no la repite.

## 16/12 — Autorrevisión (542 chats) y Bloque 60
- Embudo del día: 535 catálogo → 99 talla → 49 fotos → 26 cotización → 23 datos → 20 pedidos registrados.
- Bloque 60 (respaldo respaldos/prompt-antes-1797468056.txt): cerrar SIEMPRE con pregunta o siguiente paso (156 chats
  terminaban en «aquí quedo pendiente»); no re-saludar; no volver a pedir la talla; no pedir hashtags; total antes de
  pedir datos; 3XL/4XL → XXL; foto de diseño → «¡Buena elección!» + talla/cantidad.
- Robot sin caídas hoy (🤖 ok en todas las revisiones). Las esperas largas fueron en chats con la IA apagada (asesoras).

## 16/12 — Nuevos precios de pantalonetas (orden del dueño, imagen «Actualización oficial de precios»)
- 1 $99.900 · 2 $139.900 · 3 $179.900 (promoción principal) · 4 $219.900 · 5 $259.900 · 6 $299.900. Camisetas y por mayor
  NO cambian. Código: precios_fijos, promos, vendedor_gratis, cotizador (combo 3) y el mensaje oficial de catalogo.py.
- Prompt: 129 precios de pantalonetas reemplazados (tabla, c/u, transferencia, promos mixtas recalculadas con promos.py)
  + Bloque 61 con la tabla nueva. Respaldo: respaldos/prompt-antes-1797471031.txt.
- Aclaración del dueño (16/12): los precios nuevos rigen desde ese momento y los viejos se borran del robot. A quien ya
  venía cotizando o compró con el precio anterior se le respeta y se le cierra la venta con ese precio. Más descuento =
  pago anticipado por transferencia con 5 % (3 pantalonetas $170.905). Bloque 61 reescrito sin precios viejos.
  El corrector (`revisar_precio`) acepta el precio anterior solo en chats que ya lo tenían cotizado antes del cambio
  (precios_fijos.CAMBIO_PANTALONETAS_MS).

## 17/12 — Reglas de envío (documento del dueño)
- Envío gratis a toda Colombia y domicilio gratis en Bucaramanga, excepto zonas lejanas con aporte al flete:
  San Andrés y Providencia $70.000 · Vaupés $60.000 · Amazonas $50.000 · Guainía $50.000 · Bahía Solano $45.000
  (se dice al saber la zona, antes de pedir datos; se suma al total; no se negocia).
- Entrega: principales 2-3 días hábiles; intermedias/municipios/alejadas 3-6. Express 24 h solo si lo piden, sin costo,
  solo con pago anticipado. Anticipado (transferencia, Nequi, web) 5 %; Addi/Sistecrédito sin el 5 %.
- Prompt: Bloque 62 + regla vieja de San Andrés gratis (B46) anulada. Respaldo respaldos/prompt-antes-1797481176.txt.
- El corrector de precios no toca mensajes con aporte de flete/zona lejana ni pago anticipado/Nequi.
- Aprendizajes 20/12 (Bloque 64): 7+ de un solo producto = por mayor (8 pantalonetas = $304.000, no $332.000); nunca «ya te paso el total» sin el número; si no se sabe cuántas eligió, preguntar; objeción de precio una sola vez y sin $59.967 («una en 50» = precio, no talla); pedido registrado + más fotos = ¿sumo o cambio?; no registrar antes de que elija cómo pagar; no prometer revisar el estado del pedido (pasar a la asesora); en pantalonetas, 3XL → XXL de pantalonetas y decirlo una vez. Detectores nuevos: total prometido sin número, por mayor mal cobrado. Respaldo respaldos/prompt-antes-1797821350.txt.
  Ojo (no es del prompt): la plantilla de remarketing «Te escribimos de Open shop… 3 pantalonetas por $159.900» aún trae el precio viejo (se envió el 20/12 a un chat interno de prueba).

## 20/12 — Revisión de chats + Bloque 63
- Error del robot a un cliente (chat …1821, 20/12): registró 8 pantalonetas en $332.000 (por mayor son $304.000).
  Nota «REVISAR PRECIO» + etiqueta Por revisar para la asesora.
- Bloque 63: totales por mayor de un solo producto, nunca «ya te paso el total» sin total, sin markdown **,
  un solo mensaje por respuesta, cierre con paso fácil al despedirse, 3XL/4XL → XXL.

## 21/12 — Precios nuevos de camisetas (orden del dueño)
- Camisetas algodón peruano 220 g: 1 $109.900 · 2 $159.900 · ⭐ 3 $199.900 · 4 $249.900 · 5 $289.900 · 6 $339.900.
- Quien ya venía cotizando con el precio anterior lo conserva y se le cierra la venta con él; todo cliente nuevo, precio nuevo.
- Transferencia anticipada −5 %: 1 $104.405 · 2 $151.905 · 3 $189.905 · 4 $236.905 · 5 $275.405 · 6 $322.905.
- Por mayor y pantalonetas no cambian.
- Hecho: precios_fijos.py (CAMISETAS, CAMISETAS_ANTERIOR, CAMBIO_CAMISETAS_MS), promos, vendedor_gratis, cotizador, catálogo,
  corrector de precios (respeta precio anterior por producto), prompt (reemplazos con respaldo + Bloque 65; mezclas recalculadas).

## 24/12 — Aprender de las asesoras + quejas a Ximena (pedido del dueño)
- «Que el robot también analice cuando lo han apagado, cómo las asesoras siguen contestando y que aprenda de eso».
  `aprender_asesoras.py` separa lo que ellas escriben a mano (`sentBy`), mide qué respuestas funcionan y lista a quién le
  deben respuesta. `noche.py` corre descarga + autorrevisión + asesoras en un solo comando.
- Lo aprendido (215 chats, 4 días): confirmar «sí está disponible» → 75 % contesta y 26 % manda dirección;
  «¿deseas realizar el pedido?» → 0 de 26 mandó dirección. Bloque 69: guía que dice «1», disponibilidad y diseño de repuesto,
  no estorbar cuando la asesora cuadra el pedido, «no lo envíen», recoger el paquete, llegó mal, no suponer la ciudad.
- Alertas: «le aviso a LA asesora» ya dispara aviso (antes solo «al asesor») y las quejas salen como RECLAMO.
- `datos_pendientes`: a quien dijo «no lo envíen / ya no quiero / no gracias» no se le piden más datos.
