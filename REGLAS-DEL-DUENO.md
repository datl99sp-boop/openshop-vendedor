# Reglas del dueño para el vendedor de OpenShop

Cada corrección que da el dueño se guarda aquí **y** se aplica en el prompt del Agente IA de Logichat
(«Reglas de oro» al inicio + Bloques 15 a 25 al final). Este archivo es la memoria permanente: si algo
se pierde en el prompt, se reconstruye desde aquí. Nunca se borra una regla: se agrega o se ajusta.

## Productos y precios
- Camisetas algodón peruano 220 g (M, L, XL, XXL; quien usa S → M): 1 $99.900 · 2 $149.900 · 3 $189.900 · 4 $229.900 · 5 $269.900 · 6 $309.900.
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
