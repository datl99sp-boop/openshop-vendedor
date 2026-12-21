"""Precios, nombres de combos y promoción mixta camisetas + pantalonetas de OpenShop.

Regla mixta (definida por el dueño): la colección con más prendas paga su combo, y cada prenda de la otra
colección se cobra al PRECIO UNITARIO del paquete que completa en su propia tabla.
Ej.: 3 pantalonetas ($179.900) + 1 camiseta → la camiseta va al precio unitario del paquete de 4 camisetas
($229.900 / 4 = $57.475) → $237.375. 4 camisetas + 1 pantaloneta → pantaloneta al unitario del paquete de 5
($259.900 / 5 = $51.980). Máximo 6 prendas en total al detal.
"""
PRECIOS = {
    "camisetas": {1: 109900, 2: 159900, 3: 199900, 4: 249900, 5: 289900, 6: 339900},
    "pantalonetas": {1: 99900, 2: 139900, 3: 179900, 4: 219900, 5: 259900, 6: 299900},
}
NOMBRES_COMBO = {1: "Individual", 2: "Dúo", 3: "Trío ⭐ Mejor opción", 4: "Pack Ahorro",
                 5: "Pack Súper Ahorro", 6: "Pack Máximo Ahorro"}
MAYOR_DESDE = 7                       # un solo producto: desde 7 prendas = precio por mayor
MAYOR_MIXTO_DESDE = 8                 # camisetas + pantalonetas mezcladas: desde 8 prendas
MAYOR = {"camisetas": 45000, "pantalonetas": 38000}
OTRO = {"camisetas": "pantalonetas", "pantalonetas": "camisetas"}


def unitario(producto, paquete):
    """Precio por unidad del paquete de `paquete` prendas en la tabla de `producto`."""
    return round(PRECIOS[producto][paquete] / paquete)


def marginal(producto, posicion):
    """Precio de la prenda adicional número `posicion` (= unitario del paquete de ese tamaño)."""
    return unitario(producto, posicion)


def precio_mixto(n_cam, n_pan):
    """Total para n camisetas + n pantalonetas (máx. 6 en total). Devuelve None si no aplica."""
    if n_cam + n_pan > 6 or n_cam + n_pan < 1:
        return None
    if not n_pan:
        return PRECIOS["camisetas"][n_cam]
    if not n_cam:
        return PRECIOS["pantalonetas"][n_pan]
    opciones = []
    for base, nb, otro, no in (("camisetas", n_cam, "pantalonetas", n_pan), ("pantalonetas", n_pan, "camisetas", n_cam)):
        if nb >= no:
            opciones.append(PRECIOS[base][nb] + sum(marginal(otro, nb + k) for k in range(1, no + 1)))
    return min(opciones)


def precio_total(n_cam, n_pan):
    """Total de cualquier pedido: combos al detal hasta 6 prendas, precio por mayor desde 7."""
    total = n_cam + n_pan
    minimo = MAYOR_MIXTO_DESDE if (n_cam and n_pan) else MAYOR_DESDE
    if total >= minimo:
        return n_cam * MAYOR["camisetas"] + n_pan * MAYOR["pantalonetas"]
    return precio_mixto(n_cam, n_pan)  # None si es mezclado de 7 (ni detal ni mayor)


def oferta_cruzada(producto, n):
    """Precio de sumar 1 prenda del otro producto a un pedido de n prendas de `producto`."""
    if n >= 6:
        return None
    return OTRO[producto], marginal(OTRO[producto], n + 1)


def pesos(v):
    return "$" + f"{v:,}".replace(",", ".")


if __name__ == "__main__":
    for c in range(0, 7):
        for p in range(0, 7 - c):
            if c and p:
                print(f"{c} camiseta(s) + {p} pantaloneta(s) = {pesos(precio_mixto(c, p))}")
