"""Campo de fecha con botón de calendario, compartido por los diálogos."""

import tkinter as tk
from tkinter import ttk

from ui import theme
from ui.widgets.date_picker import abrir_calendario, cargar_icono_calendario


def crear_campo_fecha(padre, variable, al_cambiar=None):
    """Devuelve un marco con el entry de fecha y el botón de calendario unidos.

    Aplica el centrado automático del icono dentro de la altura del entry.
    """
    marco = ttk.Frame(padre)
    estilo = ttk.Style(padre)
    estilo.configure(
        "Fecha.TEntry",
        fieldbackground=theme.PANEL,
        foreground=theme.TEXTO,
        borderwidth=1,
        relief="solid",
        padding=6,
    )
    estilo.configure(
        "IconoCalendario.TButton",
        background=theme.PANEL,
        foreground=theme.TEXTO,
        borderwidth=1,
        relief="solid",
        padding=(0, 0, 0, 0),
    )
    estilo.map(
        "IconoCalendario.TButton",
        background=[("active", theme.PANEL_CLARO), ("disabled", theme.PANEL)],
    )

    entrada = ttk.Entry(
        marco, textvariable=variable, width=20, style="Fecha.TEntry"
    )
    entrada.pack(side=tk.LEFT)
    if al_cambiar is not None:
        entrada.bind("<KeyRelease>", lambda evento: al_cambiar())

    icono = cargar_icono_calendario()
    boton = ttk.Button(
        marco,
        image=icono,
        style="IconoCalendario.TButton",
        command=lambda: abrir_calendario(padre.winfo_toplevel(), variable, al_cambiar),
    )
    boton.imagen = icono  # evita que Tkinter libere la imagen
    boton.pack(side=tk.LEFT)

    # Padding automático: centra el icono dentro de la altura del campo
    # sin agregar margen horizontal ni ensanchar el contenedor.
    entrada.update_idletasks()
    boton.update_idletasks()
    sobrante = max(
        0, entrada.winfo_reqheight() - boton.winfo_reqheight()
    )
    superior = sobrante // 2
    inferior = sobrante - superior
    estilo.configure(
        "IconoCalendario.TButton", padding=(inferior, superior, superior, inferior)
    )
    return marco, entrada
