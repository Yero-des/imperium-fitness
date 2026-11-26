"""Consultas sobre la tabla `miembros`."""

from typing import List, Optional

from database.connection import obtener_conexion
from models.member import Miembro


def listar() -> List[Miembro]:
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            "SELECT * FROM miembros ORDER BY apellido, nombre, id"
        ).fetchall()
    return [Miembro.desde_fila(fila) for fila in filas]


def buscar(termino: str) -> List[Miembro]:
    """Busca por nombre completo (nombre y apellido juntos) o por celular."""
    palabras = [palabra for palabra in termino.split() if palabra]
    patron = "%" + "%".join(palabras) + "%" if palabras else "%"
    with obtener_conexion() as conexion:
        filas = conexion.execute(
            """
            SELECT * FROM miembros
            WHERE (nombre || ' ' || apellido) LIKE ? OR celular LIKE ?
            ORDER BY apellido, nombre, id
            """,
            (patron, patron),
        ).fetchall()
    return [Miembro.desde_fila(fila) for fila in filas]


def obtener(id_miembro: int) -> Optional[Miembro]:
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT * FROM miembros WHERE id = ?", (id_miembro,)
        ).fetchone()
    return Miembro.desde_fila(fila) if fila else None


def crear(miembro: Miembro) -> int:
    with obtener_conexion() as conexion:
        cursor = conexion.execute(
            """
            INSERT INTO miembros (nombre, apellido, celular, tipo)
            VALUES (?, ?, ?, ?)
            """,
            (miembro.nombre, miembro.apellido, miembro.celular, miembro.tipo),
        )
    return cursor.lastrowid


def actualizar(miembro: Miembro) -> None:
    with obtener_conexion() as conexion:
        conexion.execute(
            """
            UPDATE miembros
            SET nombre = ?, apellido = ?, celular = ?, tipo = ?
            WHERE id = ?
            """,
            (
                miembro.nombre,
                miembro.apellido,
                miembro.celular,
                miembro.tipo,
                miembro.id,
            ),
        )


def eliminar(id_miembro: int) -> None:
    """Elimina el miembro; las claves foráneas eliminan sus registros en cascada."""
    with obtener_conexion() as conexion:
        conexion.execute("DELETE FROM miembros WHERE id = ?", (id_miembro,))


def eliminar(id_miembro: int) -> None:
    """Elimina el miembro; las claves foráneas CASCADE borran sus registros."""
    with obtener_conexion() as conexion:
        conexion.execute("DELETE FROM miembros WHERE id = ?", (id_miembro,))


def existe_celular(
    celular: Optional[str], excluir_id: Optional[int] = None
) -> bool:
    if not celular:
        return False
    sql = "SELECT 1 FROM miembros WHERE celular = ?"
    parametros = [celular]
    if excluir_id is not None:
        sql += " AND id <> ?"
        parametros.append(excluir_id)
    with obtener_conexion() as conexion:
        return conexion.execute(sql, parametros).fetchone() is not None
