# Vendedor OpenShop (gratis)

Revisa cada 10 minutos los chats de WhatsApp en Logichat y, sin IA y sin costo:

- reconoce el catálogo enviado (producto y talla), cuenta las fotos que el cliente eligió y cotiza con la tabla de precios;
- mueve la etapa del Kanban: Conversaciones → Lead → Pedido → GestionarPedido (nunca retrocede ni toca Pagado, Despacho, Tránsito, Entregado o Liquidado);
- pone etiquetas Camisetas / Pantalonetas / Mayorista, el valor del negocio y una nota para el asesor;
- asigna a Fabian cuando el pedido está listo para bodega o el cliente dice que ya pagó.

Nunca le escribe a un cliente.

## Configuración
1. En el repositorio: **Settings → Secrets and variables → Actions → New repository secret**
   - Nombre: `LOGICHAT_LICENSE_KEY` · Valor: la clave de licencia de Logichat.
2. Pestaña **Actions** → *Vendedor OpenShop* → **Run workflow** para probarlo.

Los registros no muestran nombres ni teléfonos de clientes.
Para pausarlo: Actions → Vendedor OpenShop → **Disable workflow**.
