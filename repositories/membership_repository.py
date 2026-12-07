"""Consultas sobre la tabla `membresias`."""

from typing import List, Optional

from database.connection import obtener_conexion
from models.membership import Membresia
from utils.membership_code import formatear_codigo, prefijo_codigo

COLUMNAS = """
    SELECT m.*, t.nombre AS tipo_nombre,
           mi.nombre || ' ' || mi.apellido AS nombre_miembro
    FROM membresias m
    JOIN miembros mi ON mi.id = m.id_miembro
    LEFT JOIN tipos_membresia t ON t.id = m.id_tipo_membresia
"""


def listar_por_miembro(id_miembro: int) -> List[Membresia]:
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            COLUMNAS
            + " WHERE m.id_miembro = ? ORDER BY m.fecha_fin DESC, m.id DESC",
            (id_miembro,),
        ).fetchall()
    return [Membresia.desde_fila(fila) for fila in filas]


def obtener_ultima(id_miembro: int) -> Optional[Membresia]:
    """Devuelve la membresía más reciente del miembro, si tiene alguna."""
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            COLUMNAS
            + " WHERE m.id_miembro = ? "
            "ORDER BY m.fecha_inicio DESC, m.id DESC LIMIT 1",
            (id_miembro,),
        ).fetchone()
    return Membresia.desde_fila(fila) if fila else None


def ultimas_por_miembro() -> dict:
    """Devuelve la membresía más reciente de cada miembro en una sola consulta."""
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            COLUMNAS
            + """
              WHERE m.id = (
                  SELECT m2.id FROM membresias m2
                  WHERE m2.id_miembro = m.id_miembro
                  ORDER BY m2.fecha_inicio DESC, m2.id DESC LIMIT 1
              )
              """
        ).fetchall()
    return {fila["id_miembro"]: Membresia.desde_fila(fila) for fila in filas}


def vigentes_por_miembro(fecha: str) -> dict:
    """Devuelve la membresía vigente de cada miembro en una sola consulta."""
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            COLUMNAS
            + """
              WHERE m.fecha_inicio <= ? AND ? <= m.fecha_fin
              ORDER BY m.fecha_fin DESC, m.id DESC
              """,
            (fecha, fecha),
        ).fetchall()
    vigentes = {}
    for fila in filas:
        # El primero por cada miembro es el de mayor fecha_fin.
        vigentes.setdefault(fila["id_miembro"], Membresia.desde_fila(fila))
    return vigentes


def obtener_vigente(id_miembro: int, fecha: str) -> Optional[Membresia]:
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            COLUMNAS
            + """
              WHERE m.id_miembro = ? AND m.fecha_inicio <= ? AND ? <= m.fecha_fin
              ORDER BY m.fecha_fin DESC, m.id DESC LIMIT 1
              """,
            (id_miembro, fecha, fecha),
        ).fetchone()
    return Membresia.desde_fila(fila) if fila else None


def obtener_futura(id_miembro: int, fecha: str) -> Optional[Membresia]:
    """Devuelve la próxima membresía del miembro, si todavía no empieza."""
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            COLUMNAS
            + """
              WHERE m.id_miembro = ? AND m.fecha_inicio > ?
              ORDER BY m.fecha_inicio, m.id LIMIT 1
              """,
            (id_miembro, fecha),
        ).fetchone()
    return Membresia.desde_fila(fila) if fila else None


def listar_para_fecha(fecha: str, id_miembro: Optional[int] = None) -> List[Membresia]:
    sql = COLUMNAS + " WHERE m.fecha_inicio <= ? AND ? <= m.fecha_fin"
    parametros = [fecha, fecha]
    if id_miembro is not None:
        sql += " AND m.id_miembro = ?"
        parametros.append(id_miembro)
    sql += " ORDER BY mi.apellido, mi.nombre, m.fecha_fin"
    with obtener_conexion() as conexion:
        filas = conexion.execute(sql, parametros).fetchall()
    return [Membresia.desde_fila(fila) for fila in filas]


def tiene_alguna(id_miembro: int) -> bool:
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT 1 FROM membresias WHERE id_miembro = ? LIMIT 1", (id_miembro,)
        ).fetchone()
    return fila is not None


def existe_vigente_o_futura(id_miembro: int, fecha: str) -> bool:
    """Indica si hay membresía vigente hoy o que todavía no ha expirado."""
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            """
            SELECT 1 FROM membresias
            WHERE id_miembro = ? AND fecha_fin >= ? LIMIT 1
            """,
            (id_miembro, fecha),
        ).fetchone()
    return fila is not None


def _siguiente_codigo(conexion, fecha_inicio: str) -> str:
    """Calcula el siguiente código del mes/año de la fecha de inicio."""
    prefijo = prefijo_codigo(fecha_inicio)
    fila = conexion.execute(
        "SELECT MAX(CAST(SUBSTR(codigo, 7) AS INTEGER)) AS ultimo "
        "FROM membresias WHERE codigo LIKE ?",
        (f"{prefijo}-%",),
    ).fetchone()
    return formatear_codigo(prefijo, (fila["ultimo"] or 0) + 1)


def crear(membresia: Membresia) -> int:
    with obtener_conexion() as conexion:
        codigo = membresia.codigo or _siguiente_codigo(
            conexion, membresia.fecha_inicio
        )
        cursor = conexion.execute(
            """
            INSERT INTO membresias
                (codigo, id_miembro, id_tipo_membresia, fecha_inicio, fecha_fin,
                 precio_pagado)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                codigo,
                membresia.id_miembro,
                membresia.id_tipo_membresia,
                membresia.fecha_inicio,
                membresia.fecha_fin,
                membresia.precio_pagado,
            ),
        )
        membresia.codigo = codigo
    return cursor.lastrowid


def listar() -> List[Membresia]:
    """Todas las membresías registradas, con el nombre del miembro."""
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            COLUMNAS + " ORDER BY m.fecha_inicio DESC, m.id DESC"
        ).fetchall()
    return [Membresia.desde_fila(fila) for fila in filas]


def buscar(termino: str) -> List[Membresia]:
    """Busca membresías por código, nombre completo del miembro o tipo."""
    palabras = [palabra for palabra in termino.split() if palabra]
    patron = "%" + "%".join(palabras) + "%" if palabras else "%"
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            COLUMNAS
            + """
              WHERE (mi.nombre || ' ' || mi.apellido) LIKE ?
                 OR t.nombre LIKE ?
                 OR m.codigo LIKE ?
              ORDER BY m.fecha_inicio DESC, m.id DESC
              """,
            (patron, patron, patron),
        ).fetchall()
    return [Membresia.desde_fila(fila) for fila in filas]


def obtener(id_membresia: int) -> Optional[Membresia]:
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            COLUMNAS + " WHERE m.id = ?", (id_membresia,)
        ).fetchone()
    return Membresia.desde_fila(fila) if fila else None


def actualizar_fechas(id_membresia: int, fecha_inicio: str, fecha_fin: str) -> None:
    """Edita solo el periodo de una membresía existente."""
    with obtener_conexion() as conexion:
        conexion.execute(
            "UPDATE membresias SET fecha_inicio = ?, fecha_fin = ? WHERE id = ?",
            (fecha_inicio, fecha_fin, id_membresia),
        )


def eliminar(id_membresia: int) -> None:
    with obtener_conexion() as conexion:
        conexion.execute("DELETE FROM membresias WHERE id = ?", (id_membresia,))
