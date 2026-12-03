"""Paleta y estilos ttk compartidos por toda la aplicación."""

import tkinter as tk
from tkinter import ttk

FONDO = "#0F1117"
PANEL = "#1A1E29"
PANEL_CLARO = "#242A38"
TEXTO = "#F2F4F8"
TEXTO_SUAVE = "#A7AEC0"
ACENTO = "#D4AF37"
ACENTO_CLARO = "#E6C45A"
ACENTO_OSCERO = "#9C7F22"
VERDE = "#4CC38A"
VERDE_OSCURO = "#2E5D4A"
ROJO = "#E5484D"
CALENDARIO_MEMBRESIA = ACENTO  # días de la membresía vigente (amarillo de la app)
CALENDARIO_ASISTENCIA = "#2E8B57"  # días con asistencia registrada
COMBO_FONDO = "#2E3648"
COMBO_BORDE = "#5A667C"
COMBO_FLECHA = ACENTO_CLARO
BORDE_CAMPO = "#EEECE7"  # mismo borde claro que los campos ttk (clam)


def aplicar(raiz: tk.Tk) -> None:
    raiz.configure(bg=FONDO)
    estilo = ttk.Style(raiz)
    try:
        estilo.theme_use("clam")
    except tk.TclError:
        pass

    estilo.configure(
        ".",
        background=FONDO,
        foreground=TEXTO,
        fieldbackground=PANEL,
        bordercolor=PANEL_CLARO,
        insertcolor=TEXTO,
        font=("Segoe UI", 10),
    )
    estilo.configure("TFrame", background=FONDO)
    estilo.configure("Panel.TFrame", background=PANEL)
    estilo.configure("TLabel", background=FONDO, foreground=TEXTO)
    estilo.configure("Panel.TLabel", background=PANEL, foreground=TEXTO)
    estilo.configure("PanelSuave.TLabel", background=PANEL, foreground=TEXTO_SUAVE)
    estilo.configure("PanelTitulo.TLabel", background=PANEL, foreground=ACENTO,
                     font=("Segoe UI", 15, "bold"))
    estilo.configure("PanelEstado.TLabel", background=PANEL, foreground=VERDE,
                     font=("Segoe UI", 11, "bold"))
    estilo.configure("Subtitulo.TLabel", foreground=TEXTO_SUAVE,
                     font=("Segoe UI", 10))
    estilo.configure("Titulo.TLabel", foreground=ACENTO,
                     font=("Segoe UI", 21, "bold"))

    estilo.configure("TLabelframe", background=PANEL, foreground=ACENTO,
                     bordercolor=PANEL_CLARO)
    estilo.configure("TLabelframe.Label", background=PANEL, foreground=ACENTO,
                     font=("Segoe UI", 10, "bold"))

    estilo.configure("TButton", background=PANEL_CLARO, foreground=TEXTO,
                     padding=(10, 6), relief="flat")
    estilo.map("TButton", background=[("active", ACENTO_OSCERO),
                                      ("disabled", PANEL)],
               foreground=[("disabled", TEXTO_SUAVE)])
    estilo.configure("Acento.TButton", background=ACENTO, foreground="#111111",
                     padding=(12, 7), font=("Segoe UI", 10, "bold"))
    estilo.map("Acento.TButton", background=[("active", ACENTO_CLARO),
                                             ("disabled", PANEL)],
               foreground=[("disabled", TEXTO_SUAVE)])
    estilo.configure("Peligro.TButton", background=ROJO, foreground="#FFFFFF",
                     padding=(10, 6))
    estilo.map("Peligro.TButton", background=[("active", "#F26A6E"),
                                              ("disabled", PANEL)],
               foreground=[("disabled", TEXTO_SUAVE)])

    estilo.configure("TEntry", fieldbackground=PANEL, foreground=TEXTO, padding=5)
    estilo.configure(
        "TCombobox", fieldbackground=COMBO_FONDO, foreground=TEXTO,
        background=COMBO_BORDE, bordercolor=COMBO_BORDE,
        arrowcolor=COMBO_FLECHA, arrowsize=14, padding=6,
    )
    estilo.map(
        "TCombobox",
        fieldbackground=[("readonly", COMBO_FONDO), ("disabled", PANEL)],
        foreground=[("disabled", TEXTO_SUAVE)],
        bordercolor=[("focus", ACENTO)],
        arrowcolor=[("active", ACENTO)],
    )
    estilo.configure("ComboboxPopdownFrame", background=COMBO_FONDO,
                     bordercolor=COMBO_BORDE, relief="flat")
    estilo.configure("TCheckbutton", background=PANEL, foreground=TEXTO)

    estilo.configure("TNotebook", background=FONDO, borderwidth=0)
    estilo.configure("TNotebook.Tab", background=PANEL, foreground=TEXTO_SUAVE,
                     padding=(12, 6))
    estilo.map("TNotebook.Tab", background=[("selected", PANEL_CLARO)],
               foreground=[("selected", ACENTO)])

    estilo.configure("Treeview", background=PANEL, fieldbackground=PANEL,
                     foreground=TEXTO, rowheight=28, borderwidth=0)
    estilo.configure("Treeview.Heading", background=PANEL_CLARO, foreground=ACENTO,
                     font=("Segoe UI", 10, "bold"), relief="flat")
    estilo.map("Treeview", background=[("selected", ACENTO_OSCERO)])

    estilo.configure("TScrollbar", background=PANEL_CLARO, troughcolor=FONDO,
                     borderwidth=0)

    estilo.configure(
        "Acento.Horizontal.TProgressbar",
        troughcolor=PANEL,
        background=ACENTO,
        bordercolor=PANEL_CLARO,
        lightcolor=ACENTO,
        darkcolor=ACENTO,
    )
