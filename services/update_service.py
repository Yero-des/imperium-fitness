"""Consulta, descarga e instalación de actualizaciones desde GitHub.

La app compara su versión (`config.constants.VERSION`) con la del último
release publicado y, si hay una más nueva, descarga el instalador adjunto
como asset para reemplazar la versión instalada sin tocar la base de datos.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from ctypes import Structure, byref, c_int, c_ulong, c_void_p, c_wchar_p, sizeof
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import Callable, Optional, Tuple

from config.constants import (
    TIEMPO_ESPERA_ACTUALIZACION,
    URL_API_ULTIMO_RELEASE,
    URL_RELEASES_GITHUB,
    VERSION,
)
from repositories import preference_repository
from utils.dates import a_texto, desde_texto, hoy

_CLAVE_OMISION = "actualizaciones_omitir_hasta"
_RE_VERSION = re.compile(r"(\d+(?:\.\d+)+)")
_AGENTE = "ImperiumFitness-Updater"
_BLOQUE = 256 * 1024
_SEE_MASK_NOCLOSEPROCESS = 0x00000040
_SEE_MASK_FLAG_NO_UI = 0x00000400


class _ShellExecuteInfo(Structure):
    """Estructura SHELLEXECUTEINFOW para lanzar el instalador con UAC."""

    _fields_ = [
        ("cbSize", c_ulong),
        ("fMask", c_ulong),
        ("hwnd", c_void_p),
        ("lpVerb", c_wchar_p),
        ("lpFile", c_wchar_p),
        ("lpParameters", c_wchar_p),
        ("lpDirectory", c_wchar_p),
        ("nShow", c_int),
        ("hInstApp", c_void_p),
        ("lpIDList", c_void_p),
        ("lpClass", c_wchar_p),
        ("hkeyClass", c_void_p),
        ("dwHotKey", c_ulong),
        ("hIcon", c_void_p),
        ("hProcess", c_void_p),
    ]


class ErrorActualizacion(Exception):
    """Falla al consultar o descargar una actualización."""


class DescargaCancelada(Exception):
    """El usuario canceló la descarga del instalador."""


@dataclass
class Actualizacion:
    """Datos del release más reciente publicado en GitHub."""

    version: str
    notas: str
    pagina: str
    url_instalador: str
    nombre_instalador: str
    tamano_instalador: int
    sha256_instalador: Optional[str]


def esta_instalada() -> bool:
    """Indica si la app corre desde el paquete de PyInstaller."""
    return bool(getattr(sys, "frozen", False))


def _clave_version(texto: str) -> Optional[Tuple[int, ...]]:
    """Convierte 'v1.2.3' en (1, 2, 3); devuelve None si no hay versión."""
    coincidencia = _RE_VERSION.search(texto or "")
    if coincidencia is None:
        return None
    return tuple(int(parte) for parte in coincidencia.group(1).split("."))


def _texto_version(clave: Tuple[int, ...]) -> str:
    return ".".join(str(parte) for parte in clave)


def version_actual() -> Tuple[int, ...]:
    return _clave_version(VERSION) or (0,)


def _version_del_release(datos: dict) -> Tuple[int, ...]:
    """Toma la mayor versión mencionada en el tag, el nombre o los assets."""
    candidatos = [datos.get("tag_name"), datos.get("name")]
    candidatos.extend(
        activo.get("name") for activo in datos.get("assets") or []
    )
    claves = [
        clave
        for clave in (_clave_version(str(texto or "")) for texto in candidatos)
        if clave is not None
    ]
    if not claves:
        raise ErrorActualizacion(
            "El release no indica una versión válida."
        )
    return max(claves)


def _buscar_instalador(datos: dict) -> dict:
    """Devuelve el asset del instalador de Windows del release."""
    for activo in datos.get("assets") or []:
        nombre = str(activo.get("name") or "")
        if nombre.lower().endswith(".exe"):
            return activo
    raise ErrorActualizacion(
        "El release no incluye el instalador de la aplicación."
    )


def consultar_actualizacion() -> Optional[Actualizacion]:
    """Devuelve la actualización disponible, o None si ya está al día."""
    solicitud = urllib.request.Request(
        URL_API_ULTIMO_RELEASE,
        headers={
            "User-Agent": _AGENTE,
            "Accept": "application/vnd.github+json",
        },
    )
    try:
        with urllib.request.urlopen(
            solicitud, timeout=TIEMPO_ESPERA_ACTUALIZACION
        ) as respuesta:
            datos = json.load(respuesta)
    except (urllib.error.URLError, OSError, ValueError) as error:
        raise ErrorActualizacion(
            "No se pudo consultar si hay una versión nueva."
        ) from error

    if not isinstance(datos, dict) or datos.get("draft"):
        return None

    clave = _version_del_release(datos)
    if clave <= version_actual():
        return None

    instalador = _buscar_instalador(datos)
    digest = str(instalador.get("digest") or "")
    sha256 = digest.split(":", 1)[1] if digest.startswith("sha256:") else None

    return Actualizacion(
        version=_texto_version(clave),
        notas=str(datos.get("body") or "Sin notas de la versión."),
        pagina=str(datos.get("html_url") or URL_RELEASES_GITHUB),
        url_instalador=str(instalador.get("browser_download_url") or ""),
        nombre_instalador=Path(str(instalador.get("name") or "")).name,
        tamano_instalador=int(instalador.get("size") or 0),
        sha256_instalador=sha256,
    )


def _validar_url(url: str) -> None:
    """Solo permite descargas HTTPS desde GitHub."""
    partes = urllib.parse.urlsplit(url)
    host = (partes.hostname or "").lower()
    seguro = host == "github.com" or host.endswith(".githubusercontent.com")
    if partes.scheme != "https" or not seguro:
        raise ErrorActualizacion(
            "La dirección de descarga de la actualización no es segura."
        )


def _borrar(ruta: Path) -> None:
    try:
        ruta.unlink(missing_ok=True)
    except OSError:
        pass


def _verificar_instalador(ruta: Path, actualizacion: Actualizacion) -> None:
    """Comprueba tamaño y SHA-256 publicados por GitHub para el asset."""
    if not ruta.is_file() or ruta.stat().st_size == 0:
        raise ErrorActualizacion("La descarga del instalador quedó vacía.")

    tamano = ruta.stat().st_size
    if actualizacion.tamano_instalador and tamano != actualizacion.tamano_instalador:
        raise ErrorActualizacion(
            "El instalador descargado está incompleto. Inténtalo de nuevo."
        )

    if not actualizacion.sha256_instalador:
        return
    resumen = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(_BLOQUE), b""):
            resumen.update(bloque)
    if resumen.hexdigest().lower() != actualizacion.sha256_instalador.lower():
        raise ErrorActualizacion(
            "El instalador descargado no coincide con el publicado en GitHub."
        )


def descargar_actualizacion(
    actualizacion: Actualizacion,
    progreso: Optional[Callable[[int, int], None]] = None,
    cancelado: Optional[Callable[[], bool]] = None,
) -> Path:
    """Descarga el instalador en una carpeta temporal y lo verifica.

    `progreso(descargado, total)` se llama por cada bloque. Si `cancelado()`
    devuelve True se aborta con `DescargaCancelada`.
    """
    _validar_url(actualizacion.url_instalador)
    nombre = actualizacion.nombre_instalador or "instalador.exe"
    destino = Path(tempfile.mkdtemp(prefix="imperium_fitness_")) / nombre

    solicitud = urllib.request.Request(
        actualizacion.url_instalador, headers={"User-Agent": _AGENTE}
    )
    try:
        with urllib.request.urlopen(
            solicitud, timeout=TIEMPO_ESPERA_ACTUALIZACION
        ) as respuesta, open(destino, "wb") as archivo:
            total = int(
                respuesta.headers.get("Content-Length")
                or actualizacion.tamano_instalador
                or 0
            )
            descargado = 0
            while True:
                if cancelado is not None and cancelado():
                    raise DescargaCancelada()
                bloque = respuesta.read(_BLOQUE)
                if not bloque:
                    break
                archivo.write(bloque)
                descargado += len(bloque)
                if progreso is not None:
                    progreso(descargado, total)
    except DescargaCancelada:
        _borrar(destino)
        raise
    except (urllib.error.URLError, OSError) as error:
        _borrar(destino)
        raise ErrorActualizacion(
            "No se pudo descargar la actualización. Revisa tu conexión."
        ) from error

    try:
        _verificar_instalador(destino, actualizacion)
    except ErrorActualizacion:
        _borrar(destino)
        raise
    return destino


def abrir_pagina_actualizaciones(url: str = "") -> bool:
    """Abre la página del release en el navegador del sistema."""
    return webbrowser.open(url or URL_RELEASES_GITHUB)


def lanzar_instalador(ruta: Path) -> None:
    """Ejecuta el instalador en modo silencioso, con elevación en Windows.

    Inno Setup reemplaza los archivos de la aplicación y relanza la app. La
    base de datos vive en %APPDATA%, por lo que no se toca.
    """
    if not ruta.is_file():
        raise ErrorActualizacion("No se encontró el instalador descargado.")

    argumentos = (
        "/SILENT /NOCANCEL /CLOSEAPPLICATIONS /RESTARTAPPLICATIONS /NORESTART"
    )
    if os.name == "nt":
        _lanzar_con_elevacion(ruta, argumentos)
        return

    try:
        subprocess.Popen([str(ruta), *argumentos.split()])
    except OSError as error:
        raise ErrorActualizacion(
            "No se pudo iniciar el instalador de la actualización."
        ) from error


def _lanzar_con_elevacion(ruta: Path, argumentos: str) -> None:
    """Abre el instalador pidiendo permisos de administrador (UAC)."""
    from ctypes import windll  # solo existe en Windows

    info = _ShellExecuteInfo()
    info.cbSize = sizeof(info)
    info.fMask = _SEE_MASK_NOCLOSEPROCESS | _SEE_MASK_FLAG_NO_UI
    info.lpVerb = "runas"
    info.lpFile = str(ruta)
    info.lpParameters = argumentos
    info.lpDirectory = str(ruta.parent)
    info.nShow = 1

    if not windll.shell32.ShellExecuteExW(byref(info)):
        raise ErrorActualizacion(
            "Windows no permitió iniciar el instalador. "
            "Quizá rechazaste el permiso de administrador."
        )
    if info.hProcess:
        windll.kernel32.CloseHandle(info.hProcess)


def debe_comprobar() -> bool:
    """Evita volver a preguntar si el usuario ya la postergó hoy."""
    omitir_hasta = preference_repository.obtener(_CLAVE_OMISION)
    if not omitir_hasta:
        return True
    try:
        fecha = desde_texto(omitir_hasta)
    except (TypeError, ValueError):
        return True
    return hoy() >= fecha


def omitir_hasta_manana() -> None:
    """Posterga el aviso de actualización durante un día."""
    preference_repository.guardar(
        _CLAVE_OMISION, a_texto(hoy() + timedelta(days=1))
    )
