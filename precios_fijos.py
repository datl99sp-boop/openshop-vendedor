"""PRECIOS BLINDADOS por el dueño (12/12/2026; pantalonetas actualizadas por orden del dueño el 16/12; camisetas actualizadas por orden del dueño el 21/12): «hasta que yo no le diga corrige, literalmente no los corrija».
No cambiar estos números sin una orden expresa del dueño. Todo el sistema los toma de aquí y, al arrancar,
verifica que ninguna otra tabla se haya desviado (si no cuadra, la vuelta se detiene sin escribirle a nadie)."""

CAMISETAS = {1: 109900, 2: 159900, 3: 199900, 4: 249900, 5: 289900, 6: 339900}
PANTALONETAS = {1: 99900, 2: 139900, 3: 179900, 4: 219900, 5: 259900, 6: 299900}

# 16/12 (dueño): los clientes que ya venían cotizando o compraron con el precio anterior de pantalonetas
# lo conservan para cerrar la venta. Solo se usa para NO corregirles el precio; a los nuevos, la tabla de arriba.
PANTALONETAS_ANTERIOR = {1: 89900, 2: 129900, 3: 159900, 4: 199900, 5: 239900, 6: 279900}
CAMBIO_PANTALONETAS_MS = 1797474506000   # 16/12/2026 ~19:28 (hora Colombia)

# 21/12 (dueño): mismo trato para camisetas: quien ya venía cotizando con el precio anterior lo conserva.
CAMISETAS_ANTERIOR = {1: 99900, 2: 149900, 3: 189900, 4: 229900, 5: 269900, 6: 309900}
CAMBIO_CAMISETAS_MS = 1797831507000   # 21/12/2026 ~10:38 (hora Colombia)


def verificar(*tablas):
    """tablas: pares (nombre, dict, 'cam'|'pan'). Lanza error si alguna difiere de las blindadas."""
    for nombre, t, prod in tablas:
        fija = CAMISETAS if prod == "cam" else PANTALONETAS
        if {int(k): int(v) for k, v in t.items()} != fija:
            raise SystemExit(f"PRECIOS BLINDADOS: la tabla {nombre} no coincide con la del dueño. No se envía nada.")
