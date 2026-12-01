"""Entidades TipoMembresia y Membresia."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class TipoMembresia:
    nombre: str
    duracion_dias: int
    precio: float
    precio_estudiante: Optional[float] = None
    descripcion: str = ""
    activa: bool = True
    id: Optional[int] = None
    orden: int = 0

    def precio_para(self, tipo_miembro: str) -> float:
        """Precio aplicable según el tipo de miembro."""
        if tipo_miembro == "estudiante" and self.precio_estudiante is not None:
            return self.precio_estudiante
        return self.precio

    @classmethod
    def desde_fila(cls, fila) -> "TipoMembresia":
        datos = dict(fila)
        return cls(
            id=datos["id"],
            nombre=datos["nombre"],
            duracion_dias=datos["duracion_dias"],
            precio=datos["precio"],
            precio_estudiante=datos["precio_estudiante"],
            descripcion=datos["descripcion"] or "",
            activa=bool(datos["activa"]),
            orden=datos.get("orden") or 0,
        )


@dataclass
class Membresia:
    id_miembro: int
    fecha_inicio: str
    fecha_fin: str
    id_tipo_membresia: Optional[int] = None
    precio_pagado: float = 0.0
    id: Optional[int] = None
    tipo_nombre: str = ""
    nombre_miembro: str = ""
    codigo: str = ""

    def vigente_en(self, fecha: str) -> bool:
        """Una membresía es vigente cuando fecha_inicio <= fecha <= fecha_fin."""
        return self.fecha_inicio <= fecha <= self.fecha_fin

    @classmethod
    def desde_fila(cls, fila) -> "Membresia":
        datos = dict(fila)
        return cls(
            id=datos["id"],
            id_miembro=datos["id_miembro"],
            id_tipo_membresia=datos.get("id_tipo_membresia"),
            fecha_inicio=datos["fecha_inicio"],
            fecha_fin=datos["fecha_fin"],
            precio_pagado=datos.get("precio_pagado") or 0.0,
            tipo_nombre=datos.get("tipo_nombre") or "",
            nombre_miembro=datos.get("nombre_miembro") or "",
            codigo=datos.get("codigo") or "",
        )
