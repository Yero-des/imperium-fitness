"""Exportación e importación de la base de datos SQLite.

La importación valida un contrato mínimo de tablas/columnas para aceptar
copias de versiones anteriores o futuras: las columnas nuevas se agregan
luego con las migraciones de `database.schema.inicializar()`.
"""

from __future__ import annotations

import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from config.constants import RUTA_BASE_DATOS
from database.schema import inicializar

# Contrato mínimo: tablas y columnas que la app necesita sí o sí.
# Las columnas agregadas en versiones nuevas se migran al importar.
_ESQUEMA_MINIMO = {
    "miembros": {"id", "nombre", "apellido", "celular", "tipo"},
    "tipos_membresia": {"id", "nombre", "duracion_dias", "precio"},
    "membresias": {"id", "id_miembro", "fecha_inicio", "fecha_fin"},
    "asistencias": {"id", "id_miembro", "fecha_hora"},
}


class ErrorImportacion(ValueError):
    """El archivo seleccionado no es una base de datos compatible."""


def ruta_base_datos() -> Path:
    return RUTA_BASE_DATOS


def exportar(destino: Path) -> Path:
    """Copia la base de datos actual al archivo `destino`."""
    destino = Path(destino)
    if not RUTA_BASE_DATOS.exists():
        raise FileNotFoundError("No se encontró la base de datos para exportar.")
    destino.parent.mkdir(parents=True, exist_ok=True)
    # Asegura que los cambios recientes estén en disco.
    conexion = sqlite3.connect(RUTA_BASE_DATOS)
    try:
        conexion.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except sqlite3.Error:
        pass
    finally:
        conexion.close()
    shutil.copy2(RUTA_BASE_DATOS, destino)
    return destino


def _columnas(conexion: sqlite3.Connection, tabla: str) -> set[str]:
    filas = conexion.execute(f"PRAGMA table_info({tabla})").fetchall()
    return {fila[1] for fila in filas}


def _tablas(conexion: sqlite3.Connection) -> set[str]:
    filas = conexion.execute(
        "SELECT name FROM sqlite_master WHERE type='table'"
    ).fetchall()
    return {fila[0] for fila in filas}


def _eliminar_archivos_wal(ruta: Path) -> None:
    """Elimina archivos WAL/SHM asociados a una base SQLite."""
    for sufijo in ("-wal", "-shm"):
        archivo = Path(str(ruta) + sufijo)
        try:
            if archivo.exists():
                archivo.unlink()
        except OSError:
            pass


def validar(origen: Path) -> None:
    """Valida que `origen` sea una BD SQLite compatible con la app.

    Solo exige las tablas/columnas mínimas. Las columnas extra (de versiones
    más nuevas) o faltantes migrables se toleran.
    """
    origen = Path(origen)
    if not origen.exists() or not origen.is_file():
        raise ErrorImportacion("El archivo seleccionado no existe.")

    try:
        conexion = sqlite3.connect(f"file:{origen.as_posix()}?mode=ro", uri=True)
    except sqlite3.Error as error:
        raise ErrorImportacion("El archivo no es una base de datos SQLite válida.") from error

    try:
        tablas = _tablas(conexion)
        faltantes = [tabla for tabla in _ESQUEMA_MINIMO if tabla not in tablas]
        if faltantes:
            raise ErrorImportacion(
                "La base de datos no es compatible: faltan tablas requeridas "
                f"({', '.join(faltantes)})."
            )

        for tabla, requeridas in _ESQUEMA_MINIMO.items():
            presentes = _columnas(conexion, tabla)
            faltan_columnas = sorted(requeridas - presentes)
            if faltan_columnas:
                raise ErrorImportacion(
                    f"La tabla '{tabla}' no es compatible: faltan columnas "
                    f"({', '.join(faltan_columnas)})."
                )
    except sqlite3.Error as error:
        raise ErrorImportacion(
            "No se pudo leer la base de datos seleccionada."
        ) from error
    finally:
        conexion.close()


def importar(origen: Path) -> Path | None:
    """Reemplaza la base actual por `origen` tras validarla.

    Crea una copia de seguridad de la base actual antes de reemplazarla y
    ejecuta las migraciones para compatibilizar versiones antiguas/nuevas.
    Devuelve la ruta de la copia de seguridad (o None si no existía BD).
    """
    origen = Path(origen)
    if origen.resolve() == RUTA_BASE_DATOS.resolve():
        raise ErrorImportacion("El archivo seleccionado ya es la base de datos actual.")

    validar(origen)

    RUTA_BASE_DATOS.parent.mkdir(parents=True, exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d-%H%M%S")
    respaldo = RUTA_BASE_DATOS.with_name(f"{RUTA_BASE_DATOS.stem}.respaldo-{marca}.db")

    if RUTA_BASE_DATOS.exists():
        # Checkpoint para consolidar WAL antes de copiar el respaldo.
        conexion = sqlite3.connect(RUTA_BASE_DATOS)
        try:
            conexion.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        except sqlite3.Error:
            pass
        finally:
            conexion.close()
        shutil.copy2(RUTA_BASE_DATOS, respaldo)
        _eliminar_archivos_wal(respaldo)
    else:
        respaldo = None

    shutil.copy2(origen, RUTA_BASE_DATOS)
    # Evita mezclar WAL antiguo con la BD importada.
    _eliminar_archivos_wal(RUTA_BASE_DATOS)

    # Aplica migraciones para que una BD antigua quede compatible con esta
    # versión, y para que el esquema quede completo.
    try:
        inicializar()
    except Exception:
        # Si la migración falla, restauramos la base anterior.
        if respaldo and respaldo.exists():
            shutil.copy2(respaldo, RUTA_BASE_DATOS)
            _eliminar_archivos_wal(RUTA_BASE_DATOS)
            inicializar()
        raise
    return respaldo
