"""Reglas de negocio del check-in de asistencias."""

from dataclasses import dataclass
from typing import Optional

from models.membership import Membresia
from repositories import attendance_repository
from services.membership_service import obtener_vigente
from utils.dates import a_texto, hoy


@dataclass
class ResultadoCheckIn:
    exito: bool
    mensaje: str
    membresia: Optional[Membresia] = None


def registrar_checkin(id_miembro: int) -> ResultadoCheckIn:
    """Solo permite el ingreso si el miembro tiene membresía vigente hoy."""
    fecha = a_texto(hoy())
    membresia = obtener_vigente(id_miembro, fecha)
    if membresia is None:
        return ResultadoCheckIn(
            False,
            "Acceso denegado: el miembro no tiene una membresía vigente hoy.",
        )

    if attendance_repository.ya_registro_hoy(id_miembro, fecha):
        return ResultadoCheckIn(
            False,
            "El miembro ya registró asistencia hoy. "
            "Solo se permite una asistencia por día.",
            membresia,
        )

    attendance_repository.registrar(id_miembro)
    return ResultadoCheckIn(True, "Asistencia registrada correctamente.", membresia)
