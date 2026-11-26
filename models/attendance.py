"""Entidad Asistencia."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Asistencia:
    id_miembro: int
    fecha_hora: str
    id: Optional[int] = None
    nombre_miembro: str = ""

    @classmethod
    def desde_fila(cls, fila) -> "Asistencia":
        datos = dict(fila)
        return cls(
            id=datos["id"],
            id_miembro=datos["id_miembro"],
            fecha_hora=datos["fecha_hora"],
            nombre_miembro=datos.get("nombre_miembro") or "",
        )
