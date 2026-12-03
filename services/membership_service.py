"""Reglas de negocio para la vigencia y alta de membresías."""

from datetime import timedelta
from typing import Optional

from models.membership import Membresia
from repositories import membership_repository, member_repository, membership_type_repository
from utils.dates import a_texto, desde_texto, formatear_fecha, hoy, sumar_dias_inclusivo


def fecha_minima_inicio(
    id_miembro: int, fecha: Optional[str] = None
) -> Optional[str]:
    """Día siguiente al fin de la membresía vigente, o None si no hay."""
    fecha = fecha or a_texto(hoy())
    vigente = membership_repository.obtener_vigente(id_miembro, fecha)
    if vigente is None:
        return None
    try:
        siguiente = desde_texto(vigente.fecha_fin) + timedelta(days=1)
    except (TypeError, ValueError):
        return None
    return a_texto(siguiente)


def fecha_inicio_sugerida(
    id_miembro: int, fecha: Optional[str] = None
) -> str:
    """Fecha propuesta para una nueva membresía (hoy si no hay vigente)."""
    fecha = fecha or a_texto(hoy())
    return fecha_minima_inicio(id_miembro, fecha) or fecha


def crear_desde_tipo(
    id_miembro: int, id_tipo_membresia: int, fecha_inicio_texto: str
) -> Membresia:
    """Crea una membresía calculando el fin según la duración del tipo elegido."""
    miembro = member_repository.obtener(id_miembro)
    if miembro is None:
        raise ValueError("No se encontró el miembro.")

    hoy_texto = a_texto(hoy())
    futura = membership_repository.obtener_futura(id_miembro, hoy_texto)
    if futura is not None:
        raise ValueError(
            f"El miembro ya tiene una membresía futura que inicia el "
            f"{formatear_fecha(futura.fecha_inicio)}. "
            "Solo puede registrar otra cuando esta empiece."
        )

    tipo = membership_type_repository.obtener(id_tipo_membresia)
    if tipo is None:
        raise ValueError("No se encontró el tipo de membresía.")

    try:
        inicio = desde_texto(fecha_inicio_texto)
    except (TypeError, ValueError):
        raise ValueError(
            "Ingrese una fecha válida con formato AAAA-MM-DD."
        ) from None

    minima = fecha_minima_inicio(id_miembro, hoy_texto)
    if minima is not None and inicio < desde_texto(minima):
        raise ValueError(
            f"La fecha de inicio no puede ser anterior al "
            f"{formatear_fecha(minima)}."
        )

    fin = sumar_dias_inclusivo(inicio, tipo.duracion_dias)
    membresia = Membresia(
        id_miembro=id_miembro,
        id_tipo_membresia=tipo.id,
        fecha_inicio=a_texto(inicio),
        fecha_fin=a_texto(fin),
        precio_pagado=tipo.precio_para(miembro.tipo),
    )
    membresia.id = membership_repository.crear(membresia)
    return membresia


def obtener_vigente(id_miembro: int, fecha: Optional[str] = None) -> Optional[Membresia]:
    fecha = fecha or a_texto(hoy())
    return membership_repository.obtener_vigente(id_miembro, fecha)


def actualizar_fechas(
    id_membresia: int, fecha_inicio: str, fecha_fin: str
) -> Membresia:
    """Edita solo el inicio y el fin de una membresía ya registrada."""
    membresia = membership_repository.obtener(id_membresia)
    if membresia is None:
        raise ValueError("No se encontró la membresía.")

    try:
        inicio = desde_texto(fecha_inicio)
        fin = desde_texto(fecha_fin)
    except (TypeError, ValueError):
        raise ValueError(
            "Ingrese fechas válidas con formato AAAA-MM-DD."
        ) from None
    if fin < inicio:
        raise ValueError(
            "La fecha de fin no puede ser anterior a la fecha de inicio."
        )

    membresia.fecha_inicio = a_texto(inicio)
    membresia.fecha_fin = a_texto(fin)
    membership_repository.actualizar_fechas(
        membresia.id, membresia.fecha_inicio, membresia.fecha_fin
    )
    return membresia
