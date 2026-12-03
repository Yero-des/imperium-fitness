"""Compila Imperium Fitness y genera los archivos para Inno Setup.

Uso:
    python -m pip install pyinstaller
    python build.py

Genera:
    version.txt      recursos de versión del ejecutable (desde config.constants)
    dist/Imperium Fitness/   carpeta onedir con el .exe y sus recursos
    installer.iss    script listo para abrir en Inno Setup
    dist/installer/  instalador generado por Inno Setup
"""

import os
import textwrap
from pathlib import Path

from config import constants

RAIZ = constants.RAIZ_PROYECTO
NOMBRE = constants.NOMBRE_APLICACION
VERSION = constants.VERSION
ICONO = RAIZ / "static" / "image.ico"
if not ICONO.exists():
    ICONO = RAIZ / "image.ico"
RECURSOS = (
    ICONO,
    RAIZ / "static" / "calendar.svg",
    RAIZ / "static" / "calendar.png",
)
DIST = RAIZ / "dist"
BUILD = RAIZ / "build"
ARCHIVO_VERSION = RAIZ / "version.txt"
INSTALADOR = RAIZ / "installer.iss"
INSTALADOR_SALIDA = DIST / "installer"
# Identificador estable entre versiones: Inno Setup actualiza la instalación
# existente (en lugar de crear otra) cuando el AppId coincide. Se mantiene el
# mismo valor implícito que usaban las instalaciones anteriores (AppName).
APP_ID = "Imperium Fitness"


def generar_version_txt():
    """Escribe el recurso de versión de Windows con la versión de la app."""
    numeros = ", ".join(VERSION.split("."))
    contenido = textwrap.dedent(
        f"""\
        # UTF-8
        VSVersionInfo(
          ffi=FixedFileInfo(
            filevers=({numeros}, 0),
            prodvers=({numeros}, 0),
            mask=0x3f,
            flags=0x0,
            OS=0x40004,
            fileType=0x1,
            subtype=0x0,
            date=(0, 0)
            ),
          kids=[
            StringFileInfo([
              StringTable(
                u'040904B0',
                [StringStruct(u'CompanyName', u'YeroDev'),
                StringStruct(u'FileDescription', u'{NOMBRE}'),
                StringStruct(u'FileVersion', u'{VERSION}'),
                StringStruct(u'InternalName', u'{NOMBRE}'),
                StringStruct(u'OriginalFilename', u'{NOMBRE}.exe'),
                StringStruct(u'ProductName', u'{NOMBRE}'),
                StringStruct(u'ProductVersion', u'{VERSION}')])
                ]),
            VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
          ]
        )
        """
    )
    ARCHIVO_VERSION.write_text(contenido, encoding="utf-8")
    print(f"version.txt generado con la versión {VERSION}")


def generar_installer_iss(destino):
    """Escribe el script de Inno Setup apuntando a la carpeta compilada."""
    INSTALADOR_SALIDA.mkdir(parents=True, exist_ok=True)
    contenido = textwrap.dedent(
        f"""\
        [Setup]
        AppId={APP_ID}
        AppName={NOMBRE}
        AppVersion={VERSION}
        AppPublisher=YeroDev
        DefaultDirName={{autopf}}\\{NOMBRE.replace(" ", "_")}
        DefaultGroupName={NOMBRE}
        OutputDir={INSTALADOR_SALIDA}
        OutputBaseFilename=ImperiumFitness-Setup-{VERSION}
        SetupIconFile={ICONO}
        Compression=lzma2/ultra64
        SolidCompression=no
        PrivilegesRequired=admin
        CloseApplications=yes
        RestartApplications=no
        UninstallDisplayName={NOMBRE} v{VERSION}
        UninstallDisplayIcon={{app}}\\{NOMBRE}.exe

        [Files]
        Source: "{destino}\\*"; DestDir: "{{app}}"; Flags: ignoreversion recursesubdirs createallsubdirs

        [Icons]
        Name: "{{commondesktop}}\\{NOMBRE}"; Filename: "{{app}}\\{NOMBRE}.exe"; WorkingDir: "{{app}}"
        Name: "{{group}}\\{NOMBRE}"; Filename: "{{app}}\\{NOMBRE}.exe"; WorkingDir: "{{app}}"
        Name: "{{group}}\\Desinstalar {NOMBRE}"; Filename: "{{uninstallexe}}"

        [Run]
        Filename: "{{app}}\\{NOMBRE}.exe"; Flags: nowait skipifnotsilent
        Filename: "{{app}}\\{NOMBRE}.exe"; Description: "Iniciar {NOMBRE}"; Flags: nowait postinstall skipifsilent
        """
    )
    INSTALADOR.write_text(contenido, encoding="utf-8")
    print(f"installer.iss generado con la versión {VERSION}")


def main():
    try:
        from PyInstaller.__main__ import run
    except ImportError:
        raise SystemExit(
            "PyInstaller no está instalado. Ejecute: "
            "python -m pip install pyinstaller"
        )

    if not ICONO.exists():
        raise SystemExit(f"No se encontró el icono: {ICONO}")

    destino = DIST / NOMBRE
    generar_version_txt()
    print(f"Compilando {NOMBRE} v{VERSION} ...")

    run(
        [
            "--noconfirm",
            "--clean",
            "--onedir",
            "--windowed",
            "--name",
            NOMBRE,
            "--icon",
            str(ICONO),
            "--version-file",
            str(ARCHIVO_VERSION),
            *[
                opcion
                for recurso in RECURSOS
                for opcion in ("--add-data", f"{recurso}{os.pathsep}static")
            ],
            "--distpath",
            str(DIST),
            "--workpath",
            str(BUILD),
            "--specpath",
            str(RAIZ),
            str(RAIZ / "main.py"),
        ]
    )

    generar_installer_iss(destino)
    print(f"Ejecutable generado en: {destino}")
    print(f"Abra {INSTALADOR} en Inno Setup y compile el instalador.")
    print(f"El instalador quedará en: {INSTALADOR_SALIDA}")


if __name__ == "__main__":
    main()
