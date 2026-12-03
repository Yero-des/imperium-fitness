"""Constantes compartidas por todos los módulos de Imperium Fitness."""

import os
import sys
from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
NOMBRE_APLICACION = "Imperium Fitness"
VERSION = "1.1.9"
MONEDA = "S/"

TIPO_ESTUDIANTE = "estudiante"
TIPO_PERSONAL = "personal"
TIPOS_MIEMBRO = (TIPO_ESTUDIANTE, TIPO_PERSONAL)

ESTADO_VIGENTE = "VIGENTE"
ESTADO_VENCIDO = "VENCIDO"
ESTADO_FUTURA = "FUTURA"
ESTADO_SIN_MEMBRESIA = "SIN MEMBRESÍA"

# Consulta de DNI en el padrón reducido de SUNAT (servicio público, no oficial).
URL_CONSULTA_DNI = "https://ww1.sunat.gob.pe/ol-ti-itfisdenreg/itfisdenreg.htm"
TIEMPO_ESPERA_DNI = 8

# Actualizaciones: se consulta el último release publicado en GitHub y se
# descarga el instalador adjunto como asset.
REPOSITORIO_GITHUB = "Yero-des/imperium-fitness"
URL_API_ULTIMO_RELEASE = (
    f"https://api.github.com/repos/{REPOSITORIO_GITHUB}/releases/latest"
)
URL_RELEASES_GITHUB = f"https://github.com/{REPOSITORIO_GITHUB}/releases"
TIEMPO_ESPERA_ACTUALIZACION = 10


def _es_ejecutable() -> bool:
    """Indica si la app se ejecuta desde el paquete generado por PyInstaller."""
    return bool(getattr(sys, "frozen", False))


def _ruta_recurso(nombre: str) -> Path:
    """Busca recursos en `static/`, en la raíz o en el paquete compilado."""
    if _es_ejecutable():
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        return base / nombre
    for base in (RAIZ_PROYECTO / "static", RAIZ_PROYECTO):
        ruta = base / nombre
        if ruta.exists():
            return ruta
    return RAIZ_PROYECTO / "static" / nombre


RUTA_ICONO = _ruta_recurso("static/image.ico")
RUTA_CALENDARIO = _ruta_recurso("static/calendar.png")

if _es_ejecutable():
    # Program Files no es escribible: la BD vive en %APPDATA% en el instalador.
    _base_appdata = Path(os.environ.get("APPDATA") or Path.home())
    RUTA_BASE_DATOS = _base_appdata / NOMBRE_APLICACION / "imperium_fitness.db"
else:
    RUTA_BASE_DATOS = RAIZ_PROYECTO / "imperium_fitness.db"
