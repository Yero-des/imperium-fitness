"""Consultas sobre la tabla `tipos_membresia`."""

from typing import List, Optional

from database.connection import obtener_conexion
from models.membership import TipoMembresia


def listar(solo_activas: bool = False) -> List[TipoMembresia]:
    sql = "SELECT * FROM tipos_membresia"
    if solo_activas:
        sql += " WHERE activa = 1"
    sql += " ORDER BY orden, id"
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
        orden = conexion.execute(
            "SELECT COALESCE(MAX(orden), 0) + 1 FROM tipos_membresia"
        ).fetchone()[0]
        cursor = conexion.execute(
            """
            INSERT INTO tipos_membresia
                (nombre, duracion_dias, precio, precio_estudiante, descripcion,
                 activa, orden)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                tipo.nombre,
                tipo.duracion_dias,
                tipo.precio,
                tipo.precio_estudiante,
                tipo.descripcion,
                int(tipo.activa),
                orden,
            ),
        )
    return cursor.lastrowid


def reordenar(ids: List[int]) -> None:
    """Guarda el orden de los tipos tal como aparecen en la tabla."""
    with obtener_conexion() as conexion:
        conexion.executemany(
            "UPDATE tipos_membresia SET orden = ? WHERE id = ?",
            [(indice, id_tipo) for indice, id_tipo in enumerate(ids, start=1)],
        )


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
