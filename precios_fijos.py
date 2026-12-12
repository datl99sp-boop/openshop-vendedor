"""PRECIOS BLINDADOS por el dueño (12/12/2026): «hasta que yo no le diga corrige, literalmente no los corrija».
No cambiar estos números sin una orden expresa del dueño. Todo el sistema los toma de aquí y, al arrancar,
verifica que ninguna otra tabla se haya desviado (si no cuadra, la vuelta se detiene sin escribirle a nadie)."""

CAMISETAS = {1: 99900, 2: 149900, 3: 189900, 4: 229900, 5: 269900, 6: 309900}
PANTALONETAS = {1: 89900, 2: 129900, 3: 159900, 4: 199900, 5: 239900, 6: 279900}


def verificar(*tablas):
    """tablas: pares (nombre, dict, 'cam'|'pan'). Lanza error si alguna difiere de las blindadas."""
    for nombre, t, prod in tablas:
        fija = CAMISETAS if prod == "cam" else PANTALONETAS
        if {int(k): int(v) for k, v in t.items()} != fija:
            raise SystemExit(f"PRECIOS BLINDADOS: la tabla {nombre} no coincide con la del dueño. No se envía nada.")
