"""Códigos únicos de membresía con formato NOV26-1 (mes, año y secuencia)."""

from typing import Optional, Tuple

from utils.dates import desde_texto

MESES_CODIGO = (
    "ENE", "FEB", "MAR", "ABR", "MAY", "JUN",
    "JUL", "AGO", "SEP", "OCT", "NOV", "DIC",
)


def prefijo_codigo(fecha_texto: str) -> str:
    """Devuelve el prefijo de 3 letras del mes y 2 dígitos del año."""
    fecha = desde_texto(fecha_texto)
    return f"{MESES_CODIGO[fecha.month - 1]}{fecha.year % 100:02d}"


def formatear_codigo(prefijo: str, numero: int) -> str:
    """Arma el código final, por ejemplo `NOV26-1`."""
    return f"{prefijo}-{numero}"


def periodo_codigo(codigo: str) -> Optional[Tuple[int, int]]:
    """Devuelve (año completo, mes) del código, o None si no es válido."""
    prefijo, _, numero = (codigo or "").partition("-")
    mes = prefijo[:3]
    anio = prefijo[3:]
    if mes not in MESES_CODIGO or not anio.isdigit() or not numero.isdigit():
        return None
    return (2000 + int(anio), MESES_CODIGO.index(mes) + 1)


def clave_orden_codigo(codigo: str) -> Tuple[int, int, int]:
    """Clave numérica (año, mes, secuencia) para ordenar códigos."""
    prefijo, _, numero = (codigo or "").partition("-")
    mes = prefijo[:3]
    anio = prefijo[3:]
    if mes not in MESES_CODIGO or not anio.isdigit() or not numero.isdigit():
        return (9999, 13, 0)
    return (int(anio), MESES_CODIGO.index(mes) + 1, int(numero))
