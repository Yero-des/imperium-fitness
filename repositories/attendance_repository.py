"""Consultas sobre la tabla `asistencias`."""

from typing import List, Optional

from database.connection import obtener_conexion
from models.attendance import Asistencia


def registrar(id_miembro: int, fecha_hora: Optional[str] = None) -> int:
    with obtener_conexion() as conexion:
        if fecha_hora:
            cursor = conexion.execute(
                "INSERT INTO asistencias (id_miembro, fecha_hora) VALUES (?, ?)",
                (id_miembro, fecha_hora),
            )
        else:
            cursor = conexion.execute(
                "INSERT INTO asistencias (id_miembro) VALUES (?)", (id_miembro,)
            )
    return cursor.lastrowid


def listar_por_miembro(id_miembro: int, limite: int = 50) -> List[Asistencia]:
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            """
            SELECT a.*, mi.nombre || ' ' || mi.apellido AS nombre_miembro
            FROM asistencias a
            JOIN miembros mi ON mi.id = a.id_miembro
            WHERE a.id_miembro = ?
            ORDER BY a.fecha_hora DESC, a.id DESC LIMIT ?
            """,
            (id_miembro, limite),
        ).fetchall()
    return [Asistencia.desde_fila(fila) for fila in filas]


def fechas_por_miembro(id_miembro: int) -> set:
    """Devuelve las fechas (YYYY-MM-DD) con asistencia del miembro."""
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            """
            SELECT DISTINCT substr(fecha_hora, 1, 10) AS fecha
            FROM asistencias WHERE id_miembro = ?
            """,
            (id_miembro,),
        ).fetchall()
    return {fila["fecha"] for fila in filas if fila["fecha"]}


def listar_por_fecha(fecha: str, id_miembro: Optional[int] = None) -> List[Asistencia]:
    sql = """
        SELECT a.*, mi.nombre || ' ' || mi.apellido AS nombre_miembro
        FROM asistencias a
        JOIN miembros mi ON mi.id = a.id_miembro
        WHERE date(a.fecha_hora) = ?
    """
    parametros = [fecha]
    if id_miembro is not None:
        sql += " AND a.id_miembro = ?"
        parametros.append(id_miembro)
    sql += " ORDER BY a.fecha_hora DESC, a.id DESC"
    with obtener_conexion() as conexion:
        filas = conexion.execute(sql, parametros).fetchall()
    return [Asistencia.desde_fila(fila) for fila in filas]


def ids_con_asistencia(fecha: str) -> set:
    """Devuelve los ids de miembros que registraron asistencia en `fecha`."""
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            """SELECT DISTINCT id_miembro FROM asistencias
               WHERE date(fecha_hora) = ?""",
            (fecha,),
        ).fetchall()
    return {fila["id_miembro"] for fila in filas}


def ya_registro_hoy(id_miembro: int, fecha: str) -> bool:
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            """
            SELECT 1 FROM asistencias
            WHERE id_miembro = ? AND date(fecha_hora) = ? LIMIT 1
            """,
            (id_miembro, fecha),
        ).fetchone()
    return fila is not None
