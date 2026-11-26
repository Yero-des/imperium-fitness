"""Constantes compartidas por todos los módulos de Imperium Fitness."""

from pathlib import Path

RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
RUTA_BASE_DATOS = RAIZ_PROYECTO / "imperium_fitness.db"

NOMBRE_APLICACION = "Imperium Fitness"
MONEDA = "S/"

TIPO_ESTUDIANTE = "estudiante"
TIPO_PERSONAL = "personal"
TIPOS_MIEMBRO = (TIPO_ESTUDIANTE, TIPO_PERSONAL)

ESTADO_VIGENTE = "VIGENTE"
ESTADO_VENCIDO = "VENCIDO"
ESTADO_SIN_MEMBRESIA = "SIN MEMBRESÍA"
