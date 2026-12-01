"""Validaciones de entrada de datos con mensajes en español."""

import re
from typing import Optional

from config.constants import TIPOS_MIEMBRO

_RE_PALABRA_NOMBRE = re.compile(r"^[A-ZÁÉÍÓÚÜÑ]+$")
_RE_CELULAR = re.compile(r"^9\d{8}$")


def normalizar_nombre(valor: str, campo: str) -> str:
    """Normaliza a mayúsculas y valida que solo contenga letras."""
    texto = " ".join((valor or "").strip().upper().split())
    if not texto:
        raise ValueError(f"El {campo} es obligatorio.")
    palabras = texto.split(" ")
    if any(not _RE_PALABRA_NOMBRE.fullmatch(palabra) for palabra in palabras):
        raise ValueError(
            f"El {campo} solo puede contener letras (A-Z, ÁÉÍÓÚÜÑ)."
        )
    return texto


def normalizar_celular(valor: str) -> Optional[str]:
    """El celular es opcional; si se da, debe tener 9 dígitos y empezar con 9."""
    texto = (valor or "").strip()
    if not texto:
        return None
    numero = re.sub(r"[\s\-()]", "", texto)
    if not _RE_CELULAR.fullmatch(numero):
        raise ValueError(
            "El celular debe tener 9 dígitos y empezar con 9 (o dejarse vacío)."
        )
    return numero


def normalizar_anotaciones(valor: str) -> str:
    """Anotaciones opcionales: se guardan sin espacios sobrantes en los extremos."""
    return (valor or "").strip()


def validar_tipo(valor: str) -> str:
    tipo = (valor or "").strip().lower()
    if tipo not in TIPOS_MIEMBRO:
        raise ValueError("El tipo debe ser 'estudiante' o 'personal'.")
    return tipo


def validar_texto(valor: str, campo: str, maximo: int = 60) -> str:
    texto = " ".join((valor or "").strip().split())
    if not texto:
        raise ValueError(f"El {campo} es obligatorio.")
    if len(texto) > maximo:
        raise ValueError(f"El {campo} no puede superar los {maximo} caracteres.")
    return texto


def validar_entero_positivo(valor: str, campo: str) -> int:
    texto = (valor or "").strip()
    if not texto.isdigit() or int(texto) <= 0:
        raise ValueError(f"El {campo} debe ser un entero positivo.")
    return int(texto)


def validar_precio(
    valor: str, campo: str, opcional: bool = False
) -> Optional[float]:
    texto = (valor or "").strip().replace(",", ".")
    if not texto and opcional:
        return None
    try:
        precio = float(texto)
    except ValueError:
        raise ValueError(f"El {campo} debe ser un número.") from None
    if precio < 0:
        raise ValueError(f"El {campo} no puede ser negativo.")
    return round(precio, 2)
