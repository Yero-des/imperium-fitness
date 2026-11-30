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


def habilitar_ordenamiento(
    tabla, obtener_clave=None, estado_inicial=None, guardar_orden=None
):
    """
    Permite ordenar haciendo clic en los encabezados.

    `obtener_clave(iid, columna)` puede devolver un valor crudo para ordenar
    (por ejemplo una fecha ISO) cuando el texto mostrado no es ordenable.
    `estado_inicial` es una tupla (columna, ascendente) ya persistida.
    `guardar_orden(columna, ascendente)` se llama cuando el usuario cambia el
    orden. Devuelve una función para reaplicarlo tras recargar filas.
    """
    base = {columna: tabla.heading(columna, "text") for columna in tabla["columns"]}
    estado = {"columna": None, "ascendente": True}

    if estado_inicial:
        columna, ascendente = estado_inicial
        if columna in base:
            estado["columna"] = columna
            estado["ascendente"] = bool(ascendente)

    def valor(iid, columna):
        if obtener_clave is not None:
            return obtener_clave(iid, columna)
        return str(tabla.set(iid, columna)).casefold()

    def aplicar():
        columna = estado["columna"]
        if not columna:
            return
        filas = [
            (valor(iid, columna), iid) for iid in tabla.get_children()
        ]
        filas.sort(key=lambda fila: fila[0], reverse=not estado["ascendente"])
        for indice, (_, iid) in enumerate(filas):
            tabla.move(iid, "", indice)
        for nombre in base:
            tabla.heading(nombre, text=base[nombre])
        flecha = "▲" if estado["ascendente"] else "▼"
        tabla.heading(columna, text=f"{base[columna]} {flecha}")

    def ordenar(columna):
        estado["ascendente"] = (
            not estado["ascendente"] if estado["columna"] == columna else True
        )
        estado["columna"] = columna
        aplicar()
        if guardar_orden is not None:
            guardar_orden(columna, estado["ascendente"])

    for columna in base:
        tabla.heading(columna, command=lambda col=columna: ordenar(col))
    aplicar()
    return aplicar
