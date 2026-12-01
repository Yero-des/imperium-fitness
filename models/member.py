"""Entidad Miembro."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Miembro:
    nombre: str
    apellido: str
    celular: Optional[str]
    tipo: str
    id: Optional[int] = None
    fecha_registro: str = ""
    anotaciones: str = ""

    @property
    def nombre_completo(self) -> str:
        return f"{self.nombre} {self.apellido}"

    @classmethod
    def desde_fila(cls, fila) -> "Miembro":
        return cls(
            id=fila["id"],
            nombre=fila["nombre"],
            apellido=fila["apellido"],
            celular=fila["celular"],
            tipo=fila["tipo"],
            fecha_registro=fila["fecha_registro"],
            anotaciones=fila["anotaciones"] or "",
        )
