"""Reglas de negocio para la vigencia y alta de membresías."""

from typing import Optional

from models.membership import Membresia
from repositories import membership_repository, member_repository, membership_type_repository
from utils.dates import a_texto, desde_texto, formatear_fecha, hoy, sumar_dias_inclusivo


def crear_desde_tipo(
    id_miembro: int, id_tipo_membresia: int, fecha_inicio_texto: str
) -> Membresia:
    """Crea una membresía calculando el fin según la duración del tipo elegido."""
    miembro = member_repository.obtener(id_miembro)
    if miembro is None:
        raise ValueError("No se encontró el miembro.")

    hoy_texto = a_texto(hoy())
    vigente = membership_repository.obtener_vigente(id_miembro, hoy_texto)
    if vigente is not None:
        raise ValueError(
            f"El miembro ya tiene una membresía vigente hasta el "
            f"{formatear_fecha(vigente.fecha_fin)}. "
            "Solo puede registrar una nueva cuando expire."
        )
    if membership_repository.existe_vigente_o_futura(id_miembro, hoy_texto):
        raise ValueError(
            "El miembro ya cuenta con una membresía que aún no ha expirado. "
            "Solo puede registrar una nueva si no tiene membresía o si esta "
            "ya expiró."
        )

    tipo = membership_type_repository.obtener(id_tipo_membresia)
    if tipo is None:
        raise ValueError("No se encontró el tipo de membresía.")

    inicio = desde_texto(fecha_inicio_texto)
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
