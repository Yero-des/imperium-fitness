"""Gestión de la conexión a la base de datos SQLite."""

import sqlite3
from contextlib import contextmanager

from config.constants import RUTA_BASE_DATOS


@contextmanager
def obtener_conexion():
    """Entrega una conexión configurada y garantiza commit/rollback y cierre."""
    RUTA_BASE_DATOS.parent.mkdir(parents=True, exist_ok=True)
    conexion = sqlite3.connect(RUTA_BASE_DATOS)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    try:
        yield conexion
        conexion.commit()
    except Exception:
        conexion.rollback()
        raise
    finally:
        conexion.close()
