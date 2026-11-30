"""Preferencias persistentes de la interfaz, almacenadas en la BD principal."""

from typing import Optional

from database.connection import obtener_conexion


def obtener(clave: str, valor_por_defecto: Optional[str] = None) -> Optional[str]:
    """Devuelve el valor guardado para `clave`, o el valor por defecto."""
    with obtener_conexion() as conexion:
        fila = conexion.execute(
            "SELECT valor FROM preferencias WHERE clave = ?", (clave,)
        ).fetchone()
    return fila["valor"] if fila is not None else valor_por_defecto


def guardar(clave: str, valor: str) -> None:
    """Crea o actualiza una preferencia."""
    with obtener_conexion() as conexion:
        conexion.execute(
            """INSERT INTO preferencias (clave, valor) VALUES (?, ?)
               ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor""",
            (clave, str(valor)),
        )
