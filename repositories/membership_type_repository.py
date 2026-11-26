"""Consultas sobre la tabla `tipos_membresia`."""

from typing import List, Optional

from database.connection import obtener_conexion
from models.membership import TipoMembresia


def listar(solo_activas: bool = False) -> List[TipoMembresia]:
    sql = "SELECT * FROM tipos_membresia"
    if solo_activas:
        sql += " WHERE activa = 1"
    sql += " ORDER BY duracion_dias, id"
    with obtener_conexion() as conexion:
        filas = conexion.execute(sql).fetchall()
    return [TipoMembresia.desde_fila(fila) for fila in filas]


def obtener(id_tipo: int) -> Optional[TipoMembresia]:
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT * FROM tipos_membresia WHERE id = ?", (id_tipo,)
        ).fetchone()
    return TipoMembresia.desde_fila(fila) if fila else None


def crear(tipo: TipoMembresia) -> int:
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            """
            INSERT INTO tipos_membresia
                (nombre, duracion_dias, precio, precio_estudiante, descripcion, activa)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                tipo.nombre,
                tipo.duracion_dias,
                tipo.precio,
                tipo.precio_estudiante,
                tipo.descripcion,
                int(tipo.activa),
            ),
        )
    return cursor.lastrowid


def actualizar(tipo: TipoMembresia) -> None:
    with obtener_conexion() as conexion:
        conexion.execute(
            """
            UPDATE tipos_membresia
            SET nombre = ?, duracion_dias = ?, precio = ?, precio_estudiante = ?,
                descripcion = ?, activa = ?
            WHERE id = ?
            """,
            (
                tipo.nombre,
                tipo.duracion_dias,
                tipo.precio,
                tipo.precio_estudiante,
                tipo.descripcion,
                int(tipo.activa),
                tipo.id,
            ),
        )


def existe_nombre(nombre: str, excluir_id: Optional[int] = None) -> bool:
    sql = "SELECT 1 FROM tipos_membresia WHERE LOWER(nombre) = LOWER(?)"
    parametros = [nombre]
    if excluir_id is not None:
        sql += " AND id <> ?"
        parametros.append(excluir_id)
    with obtener_conexion() as conexion:
        return conexion.execute(sql, parametros).fetchone() is not None
