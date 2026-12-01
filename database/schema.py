"""Creación del esquema y carga de los tipos de membresía por defecto."""

from database.connection import obtener_conexion
from utils.membership_code import formatear_codigo, prefijo_codigo

TIPOS_POR_DEFECTO = (
    ("1/2 mes", 15, 30.0, None, "15 días", 1, 1),
    ("1 mes", 30, 60.0, 40.0, "La más pedida", 1, 2),
    ("3 meses", 90, 150.0, None, "", 1, 3),
    ("6 meses + 1 mes gratis", 210, 250.0, None, "6 meses pagados + 1 mes gratis", 1, 4),
)

ESQUEMA_SQL = """
CREATE TABLE IF NOT EXISTS miembros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    apellido TEXT NOT NULL,
    celular TEXT UNIQUE,
    tipo TEXT NOT NULL CHECK (tipo IN ('estudiante', 'personal')),
    anotaciones TEXT NOT NULL DEFAULT '',
    fecha_registro TEXT NOT NULL DEFAULT (date('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS tipos_membresia (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    duracion_dias INTEGER NOT NULL CHECK (duracion_dias > 0),
    precio REAL NOT NULL CHECK (precio >= 0),
    precio_estudiante REAL CHECK (precio_estudiante IS NULL OR precio_estudiante >= 0),
    descripcion TEXT NOT NULL DEFAULT '',
    activa INTEGER NOT NULL DEFAULT 1,
    orden INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS membresias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT,
    id_miembro INTEGER NOT NULL REFERENCES miembros(id) ON DELETE CASCADE,
    id_tipo_membresia INTEGER REFERENCES tipos_membresia(id) ON DELETE SET NULL,
    fecha_inicio TEXT NOT NULL,
    fecha_fin TEXT NOT NULL,
    precio_pagado REAL NOT NULL DEFAULT 0,
    CHECK (fecha_fin >= fecha_inicio)
);

CREATE TABLE IF NOT EXISTS asistencias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    id_miembro INTEGER NOT NULL REFERENCES miembros(id) ON DELETE CASCADE,
    fecha_hora TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_miembros_nombre ON miembros(apellido, nombre);
CREATE INDEX IF NOT EXISTS idx_membresias_vigencia ON membresias(id_miembro, fecha_inicio, fecha_fin);
CREATE INDEX IF NOT EXISTS idx_membresias_fecha ON membresias(fecha_inicio, fecha_fin);
CREATE INDEX IF NOT EXISTS idx_asistencias_miembro ON asistencias(id_miembro, fecha_hora);
CREATE INDEX IF NOT EXISTS idx_asistencias_fecha ON asistencias(fecha_hora);

CREATE TABLE IF NOT EXISTS preferencias (
    clave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
"""


def _migrar_celular_opcional(conexion):
    """Adapta bases existentes donde `celular` era obligatorio."""
    columnas = {
        fila["name"]: fila
        for fila in conexion.execute("PRAGMA table_info(miembros)")
    }
    celular = columnas.get("celular")
    if celular is None or not celular["notnull"]:
        return

    conexion.commit()
    conexion.execute("PRAGMA foreign_keys = OFF")
    conexion.executescript(
        """
        CREATE TABLE miembros_migracion (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            apellido TEXT NOT NULL,
            celular TEXT UNIQUE,
            tipo TEXT NOT NULL CHECK (tipo IN ('estudiante', 'personal')),
            fecha_registro TEXT NOT NULL DEFAULT (date('now', 'localtime'))
        );
        INSERT INTO miembros_migracion
            (id, nombre, apellido, celular, tipo, fecha_registro)
        SELECT id, nombre, apellido, celular, tipo, fecha_registro FROM miembros;
        DROP TABLE miembros;
        ALTER TABLE miembros_migracion RENAME TO miembros;
        CREATE INDEX IF NOT EXISTS idx_miembros_nombre ON miembros(apellido, nombre);
        """
    )
    conexion.execute("PRAGMA foreign_keys = ON")


def _asignar_orden_actual(conexion):
    """Numera los tipos siguiendo el orden que tenían antes de la migración."""
    filas = conexion.execute(
        "SELECT id FROM tipos_membresia ORDER BY duracion_dias, id"
    ).fetchall()
    conexion.executemany(
        "UPDATE tipos_membresia SET orden = ? WHERE id = ?",
        [(indice, fila["id"]) for indice, fila in enumerate(filas, start=1)],
    )


def _migrar_orden_tipos(conexion):
    """Agrega `orden` a bases existentes sin perder el orden previo."""
    columnas = {
        fila["name"]
        for fila in conexion.execute("PRAGMA table_info(tipos_membresia)")
    }
    if "orden" not in columnas:
        conexion.execute(
            "ALTER TABLE tipos_membresia "
            "ADD COLUMN orden INTEGER NOT NULL DEFAULT 0"
        )
        _asignar_orden_actual(conexion)
    elif not conexion.execute(
        "SELECT 1 FROM tipos_membresia WHERE orden > 0 LIMIT 1"
    ).fetchone():
        _asignar_orden_actual(conexion)


def _migrar_anotaciones_miembros(conexion):
    """Agrega las anotaciones opcionales del miembro a bases existentes."""
    columnas = {
        fila["name"] for fila in conexion.execute("PRAGMA table_info(miembros)")
    }
    if "anotaciones" not in columnas:
        conexion.execute(
            "ALTER TABLE miembros ADD COLUMN anotaciones TEXT NOT NULL DEFAULT ''"
        )


def _generar_codigos_faltantes(conexion):
    """Completa los códigos una sola vez, numerando por mes y año de inicio."""
    faltantes = conexion.execute(
        "SELECT id, fecha_inicio FROM membresias "
        "WHERE codigo IS NULL OR codigo = '' ORDER BY fecha_inicio, id"
    ).fetchall()
    if not faltantes:
        return

    contadores = {}
    for fila in conexion.execute(
        "SELECT codigo FROM membresias WHERE codigo IS NOT NULL AND codigo <> ''"
    ):
        prefijo, _, numero = (fila["codigo"] or "").partition("-")
        if numero.isdigit():
            contadores[prefijo] = max(contadores.get(prefijo, 0), int(numero))

    for fila in faltantes:
        try:
            prefijo = prefijo_codigo(fila["fecha_inicio"])
        except ValueError:
            continue
        siguiente = contadores.get(prefijo, 0) + 1
        contadores[prefijo] = siguiente
        conexion.execute(
            "UPDATE membresias SET codigo = ? WHERE id = ?",
            (formatear_codigo(prefijo, siguiente), fila["id"]),
        )


def _migrar_codigo_membresias(conexion):
    """Agrega `codigo` a bases existentes y garantiza que no se repita."""
    columnas = {
        fila["name"] for fila in conexion.execute("PRAGMA table_info(membresias)")
    }
    if "codigo" not in columnas:
        conexion.execute("ALTER TABLE membresias ADD COLUMN codigo TEXT")

    _generar_codigos_faltantes(conexion)
    conexion.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_membresias_codigo "
        "ON membresias(codigo)"
    )


def _limpiar_orden_membresias_guardado(conexion):
    """El panel Membresías ya no guarda orden: elimina la preferencia antigua."""
    conexion.execute(
        "DELETE FROM preferencias WHERE clave = 'orden_tabla_membresias'"
    )


def inicializar():
    """Crea las tablas (si no existen), migra y siembra los tipos iniciales."""
    with obtener_conexion() as conexion:
        conexion.executescript(ESQUEMA_SQL)
        _migrar_celular_opcional(conexion)
        _migrar_anotaciones_miembros(conexion)
        _migrar_orden_tipos(conexion)
        _migrar_codigo_membresias(conexion)
        _limpiar_orden_membresias_guardado(conexion)
        conexion.executemany(
            """
            INSERT OR IGNORE INTO tipos_membresia
                (nombre, duracion_dias, precio, precio_estudiante, descripcion,
                 activa, orden)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            TIPOS_POR_DEFECTO,
        )
