"""Consulta de nombres y apellidos por DNI en datos públicos de SUNAT."""

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Tuple

from config.constants import TIEMPO_ESPERA_DNI, URL_CONSULTA_DNI

_RE_DNI = re.compile(r"^\d{8}$")
_RE_LETRAS = re.compile(r"[^A-ZÁÉÍÓÚÜÑ ]")
_AGENTE = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


class ErrorConsultaDni(Exception):
    """Falla al consultar el DNI, con un mensaje apto para el usuario."""


def _limpiar(texto: str) -> str:
    """Deja solo letras en mayúsculas y espacios simples."""
    limpio = _RE_LETRAS.sub(" ", (texto or "").upper())
    return " ".join(limpio.split())


def consultar_dni(dni: str) -> Tuple[str, str]:
    """Devuelve (nombre, apellido) de un DNI de 8 dígitos.

    Usa la consulta pública del padrón reducido de SUNAT (no oficial).
    Lanza `ErrorConsultaDni` si no hay datos o si la consulta falla.
    """
    numero = (dni or "").strip()
    if not _RE_DNI.fullmatch(numero):
        raise ErrorConsultaDni("El DNI debe tener 8 dígitos.")

    consulta = urllib.parse.urlencode(
        {"accion": "obtenerDatosDni", "numDocumento": numero}
    )
    solicitud = urllib.request.Request(
        f"{URL_CONSULTA_DNI}?{consulta}",
        headers={"User-Agent": _AGENTE, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(solicitud, timeout=TIEMPO_ESPERA_DNI) as respuesta:
            contenido = respuesta.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError) as error:
        raise ErrorConsultaDni(
            "No se pudo consultar el DNI. Verifica tu conexión."
        ) from error

    try:
        datos = json.loads(contenido)
    except json.JSONDecodeError as error:
        raise ErrorConsultaDni(
            "La consulta del DNI devolvió una respuesta no válida."
        ) from error

    lista = datos.get("lista") if isinstance(datos, dict) else None
    if not isinstance(lista, list) or not lista:
        raise ErrorConsultaDni("No se encontraron datos para ese DNI.")

    registro = lista[0] if isinstance(lista[0], dict) else {}
    texto = str(registro.get("nombresapellidos") or "")
    if "," not in texto:
        raise ErrorConsultaDni("No se encontraron datos para ese DNI.")

    apellidos, nombres = texto.split(",", 1)
    nombre = _limpiar(nombres)
    apellido = _limpiar(apellidos)
    if not nombre or not apellido:
        raise ErrorConsultaDni("No se encontraron datos para ese DNI.")
    return nombre, apellido
