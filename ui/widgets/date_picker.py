"""Selector de fechas mensual implementado solo con Tkinter."""

import calendar
import tkinter as tk
from datetime import date
from tkinter import ttk

from config.constants import RUTA_CALENDARIO
from ui import theme
from utils.dates import MESES


def cargar_icono_calendario():
    """Carga el icono del SVG del usuario rasterizado en `static/`."""
    return tk.PhotoImage(file=str(RUTA_CALENDARIO))


def _centrar(ventana, padre):
    ventana.update_idletasks()
    try:
        x = padre.winfo_rootx() + (padre.winfo_width() - ventana.winfo_width()) // 2
        y = padre.winfo_rooty() + (padre.winfo_height() - ventana.winfo_height()) // 2
    except (AttributeError, tk.TclError):
        x = (ventana.winfo_screenwidth() - ventana.winfo_width()) // 2
        y = (ventana.winfo_screenheight() - ventana.winfo_height()) // 2
    ventana.geometry(f"+{max(x, 0)}+{max(y, 0)}")


def abrir_calendario(padre, variable, al_cambiar=None):
    """Muestra un calendario y guarda la fecha elegida como AAAA-MM-DD."""
    try:
        elegida = date.fromisoformat(variable.get().strip()[:10])
    except (AttributeError, TypeError, ValueError):
        elegida = date.today()

    toplevel = padre.winfo_toplevel()
    grab_anterior = ""
    try:
        grab_anterior = padre.tk.call("grab", "current")
    except tk.TclError:
        pass
    if grab_anterior:
        padre.tk.call("grab", "release", grab_anterior)

    ventana = tk.Toplevel(toplevel)
    ventana.title("Seleccionar fecha")
    ventana.transient(toplevel)
    ventana.resizable(False, False)
    ventana.configure(bg=theme.FONDO)
    ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)

    mes_actual = [elegida.year, elegida.month]
    semanas = calendar.Calendar(firstweekday=calendar.MONDAY)

    cabecera = ttk.Frame(ventana, style="Panel.TFrame", padding=8)
    cabecera.pack(fill=tk.X)
    ttk.Button(cabecera, text="◀", width=3,
               command=lambda: cambiar_mes(-1)).pack(side=tk.LEFT)
    etiqueta_mes = ttk.Label(
        cabecera, style="PanelTitulo.TLabel", font=("Segoe UI", 11, "bold")
    )
    etiqueta_mes.pack(side=tk.LEFT, expand=True)
    ttk.Button(cabecera, text="▶", width=3,
               command=lambda: cambiar_mes(1)).pack(side=tk.RIGHT)

    cuadricula = ttk.Frame(ventana, padding=(8, 4, 8, 8))
    cuadricula.pack()

    for columna, nombre in enumerate(
        ("Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom")
    ):
        ttk.Label(cuadricula, text=nombre, style="Subtitulo.TLabel",
                  anchor=tk.CENTER).grid(row=0, column=columna, padx=2, pady=2)

    def elegir(anio, mes, dia):
        variable.set(date(anio, mes, dia).isoformat())
        if al_cambiar is not None:
            al_cambiar()
        ventana.destroy()

    def dibujar():
        for widget in cuadricula.grid_slaves():
            if int(widget.grid_info()["row"]) > 0:
                widget.destroy()
        anio, mes = mes_actual
        etiqueta_mes.configure(text=f"{MESES[mes - 1]} {anio}")
        for fila, semana in enumerate(semanas.monthdayscalendar(anio, mes), start=1):
            for columna, dia in enumerate(semana):
                if dia == 0:
                    ttk.Label(cuadricula, text="").grid(
                        row=fila, column=columna, padx=2, pady=2
                    )
                    continue
                estilo = (
                    "Acento.TButton"
                    if (anio, mes, dia) == (elegida.year, elegida.month, elegida.day)
                    else "TButton"
                )
                ttk.Button(
                    cuadricula, text=str(dia), width=3, style=estilo,
                    command=lambda a=anio, m=mes, d=dia: elegir(a, m, d),
                ).grid(row=fila, column=columna, padx=2, pady=2)

    def cambiar_mes(delta):
        mes_actual[1] += delta
        if mes_actual[1] < 1:
            mes_actual[1] = 12
            mes_actual[0] -= 1
        elif mes_actual[1] > 12:
            mes_actual[1] = 1
            mes_actual[0] += 1
        dibujar()

    dibujar()
    _centrar(ventana, toplevel)
    ventana.grab_set()
    ventana.wait_window(ventana)
    if grab_anterior:
        try:
            padre.tk.call("grab", "set", grab_anterior)
        except tk.TclError:
            pass
