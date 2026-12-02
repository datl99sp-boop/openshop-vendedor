"""Reglas compartidas para actualizar contactos de Logichat (etapa, asesor, etiquetas, valor y notas)."""
import os
import re
import time
from datetime import datetime

import logichat

ASESOR_PEDIDOS = os.environ.get("VENDEDOR_ASESOR", "Fabian")

# Etapas que el vendedor puede manejar, en orden. Las demás (Pagado, Despacho, Tránsito,
# Entregado, Liquidado) son de las personas: si el chat ya está ahí, no se toca.
ETAPAS_IA = ["Conversaciones", "Lead", "Pedido", "GestionarPedido"]
ETAPA_PERDIDO = "Perdido"
INICIO_NOTA = "── 🤖 Vendedor IA ──"
FIN_NOTA = "── fin IA ──"


def decidir_cambios(contacto, a, etapas, asesores, etiquetas):
    """Traduce el análisis en cambios al contacto, sin retroceder etapas ni tocar etapas humanas."""
    por_nombre = {e["name"]: e for e in etapas}
    actual = contacto.get("stageName") or ""
    cambios = {}

    if actual and actual not in ETAPAS_IA and actual != ETAPA_PERDIDO:
        pass  # etapa de personas (Pagado, Despacho...): no se mueve
    elif a["etapa"] == ETAPA_PERDIDO:
        if actual in ("", "Conversaciones", "Lead") and ETAPA_PERDIDO in por_nombre:
            cambios["stage"] = por_nombre[ETAPA_PERDIDO]
    else:
        nivel_actual = ETAPAS_IA.index(actual) if actual in ETAPAS_IA else -1
        nivel_nuevo = ETAPAS_IA.index(a["etapa"])
        if nivel_nuevo > nivel_actual and a["etapa"] in por_nombre:
            cambios["stage"] = por_nombre[a["etapa"]]

    destino = (cambios.get("stage") or {}).get("name") or actual
    if (destino == "GestionarPedido" or a["comprobante_de_pago"]) and not contacto.get("advisorId"):
        asesor = next((x for x in asesores if x["name"].lower() == ASESOR_PEDIDOS.lower()), None)
        if asesor:
            cambios["advisor"] = asesor
    if a["total_cotizado"] and a["total_cotizado"] != (contacto.get("dealValue") or 0):
        cambios["dealValue"] = a["total_cotizado"]
    actuales = list(contacto.get("labels") or [])
    nuevas = [l for l in etiquetas if l["name"].lower() in
              {"camisetas": ["camisetas"], "pantalonetas": ["pantalonetas"],
               "ambos": ["camisetas", "pantalonetas"]}.get(a["producto"], [])]
    if a["cantidad_prendas"] >= 12:
        nuevas += [l for l in etiquetas if l["name"].lower() == "mayorista"]
    faltan = [l for l in nuevas if l["id"] not in actuales]
    if faltan:
        cambios["labels"] = actuales + [l["id"] for l in faltan]
        if not contacto.get("labelId"):
            cambios["label"] = faltan[0]
    cambios["nota"] = nota_ia(a)
    return cambios


def nota_ia(a):
    limpias = [re.sub(r"^\s*\d+[.)]\s*", "", d) for d in a["descripcion_fotos"]]
    fotos = "\n".join(f"  {i + 1}. {d}" for i, d in enumerate(limpias))
    partes = [
        INICIO_NOTA,
        a["resumen_para_asesor"].strip(),
        f"Prendas: {a['cantidad_prendas']} {a['producto']} · Talla: {a['talla'] or '?'} · Total: ${a['total_cotizado']:,}".replace(",", "."),
        f"Pago: {a['modalidad_pago'] or '?'} · Ciudad: {a['ciudad'] or '?'}",
    ]
    if fotos:
        partes.append("Fotos elegidas:\n" + fotos)
    if a["datos_faltantes"]:
        partes.append("Falta: " + ", ".join(a["datos_faltantes"]))
    partes.append("Siguiente paso: " + a["siguiente_paso"])
    partes.append(f"(actualizado {datetime.now():%d/%m %H:%M})")
    partes.append(FIN_NOTA)
    return "\n".join(partes)


def fusionar_nota(notas_actuales, nueva):
    """Reemplaza solo el bloque de la IA; las notas escritas por personas se conservan."""
    notas_actuales = notas_actuales or ""
    if INICIO_NOTA in notas_actuales and FIN_NOTA in notas_actuales:
        antes = notas_actuales.split(INICIO_NOTA)[0].rstrip()
        despues = notas_actuales.split(FIN_NOTA, 1)[1].lstrip()
        notas_actuales = (antes + "\n\n" + despues).strip()
    return (nueva + ("\n\n" + notas_actuales if notas_actuales else "")).strip()


def aplicar(telefono, contacto, cambios):
    campos = {"notes": fusionar_nota(contacto.get("notes"), cambios["nota"])}
    if "stage" in cambios:
        campos.update(stageId=cambios["stage"]["id"], stageName=cambios["stage"]["name"])
    if "advisor" in cambios:
        campos.update(advisorId=cambios["advisor"]["id"], advisorName=cambios["advisor"]["name"])
    if "dealValue" in cambios:
        campos["dealValue"] = cambios["dealValue"]
    if "labels" in cambios:
        campos["labels"] = cambios["labels"]
    if "label" in cambios:
        campos.update(labelId=cambios["label"]["id"], labelName=cambios["label"]["name"])
    campos["updatedAt"] = int(time.time() * 1000)
    return logichat.request("PATCH", f"/api/contacts/{telefono}", campos)


