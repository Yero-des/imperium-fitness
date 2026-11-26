"""Fábrica de tablas (ttk.Treeview) con barra de desplazamiento."""

import tkinter as tk
from tkinter import ttk


def crear_tabla(padre, columnas, anchos=None, altura=12):
    """Devuelve (marco, treeview) listo para insertar filas."""
    marco = ttk.Frame(padre)
    tabla = ttk.Treeview(
        marco, columns=columnas, show="headings", selectmode="browse", height=altura
    )
    desplazamiento = ttk.Scrollbar(marco, orient=tk.VERTICAL, command=tabla.yview)
    tabla.configure(yscrollcommand=desplazamiento.set)
    desplazamiento.pack(side=tk.RIGHT, fill=tk.Y)
    tabla.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

    for indice, columna in enumerate(columnas):
        tabla.heading(columna, text=columna)
        tabla.column(columna, width=anchos[indice] if anchos else 140, anchor=tk.W)
    return marco, tabla
