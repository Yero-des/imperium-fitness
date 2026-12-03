"""Calendario compacto con la membresía vigente y las asistencias del miembro."""

import calendar
from datetime import date

import tkinter as tk
from tkinter import ttk

from ui import theme
from utils.dates import DIAS_SEMANA, MESES, desde_texto


def _mes_desplazado(fecha: date, cantidad: int) -> date:
    """Devuelve el primer día del mes `fecha` desplazado `cantidad` meses."""
    total = fecha.year * 12 + (fecha.month - 1) + cantidad
    return date(total // 12, total % 12 + 1, 1)


class CalendarioMiembro(ttk.Frame):
    """Pinta la membresía actual con el color de su tipo y las asistencias."""

    def __init__(self, master):
        super().__init__(master, style="Panel.TFrame")
        hoy = date.today()
        self.fecha_actual = hoy.replace(day=1)
        self.mes_minimo = self.fecha_actual
        self.mes_maximo = self.fecha_actual
        self.rango_membresia = None
        self.color_membresia = theme.CALENDARIO_MEMBRESIA
        self.etiqueta_membresia = "Membresía"
        self.dias_asistencia = set()
        self._dias = []
        self._celdas = {}
        self._construir()
        self.refrescar()

    def _construir(self):
        cabecera = ttk.Frame(self, style="Panel.TFrame")
        cabecera.pack(fill=tk.X, pady=(0, 8))

        self.boton_anterior = ttk.Button(
            cabecera, text="◀", width=3, command=self._mes_anterior
        )
        self.boton_anterior.pack(side=tk.LEFT)
        self.etiqueta_mes = ttk.Label(
            cabecera,
            style="Panel.TLabel",
            anchor=tk.CENTER,
            font=("Segoe UI", 11, "bold"),
            foreground=theme.ACENTO,
        )
        self.etiqueta_mes.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.boton_siguiente = ttk.Button(
            cabecera, text="▶", width=3, command=self._mes_siguiente
        )
        self.boton_siguiente.pack(side=tk.RIGHT)

        rejilla = ttk.Frame(self, style="Panel.TFrame")
        rejilla.pack(fill=tk.BOTH, expand=True)
        for columna, nombre in enumerate(DIAS_SEMANA):
            ttk.Label(
                rejilla,
                text=nombre,
                style="PanelSuave.TLabel",
                anchor=tk.CENTER,
                font=("Segoe UI", 9, "bold"),
            ).grid(row=0, column=columna, sticky="nsew", pady=(0, 4))
        for fila in range(1, 7):
            rejilla.grid_rowconfigure(fila, weight=1)
            for columna in range(7):
                celda = tk.Label(
                    rejilla,
                    text="",
                    bg=theme.PANEL_CLARO,
                    fg=theme.TEXTO,
                    relief=tk.FLAT,
                    borderwidth=0,
                    highlightthickness=2,
                    highlightbackground=theme.PANEL_CLARO,
                    highlightcolor=theme.ACENTO,
                    font=("Segoe UI", 9, "bold"),
                    anchor=tk.CENTER,
                )
                celda.grid(
                    row=fila,
                    column=columna,
                    sticky="nsew",
                    padx=1,
                    pady=1,
                )
                self._celdas[(fila, columna)] = celda
        for columna in range(7):
            rejilla.grid_columnconfigure(columna, weight=1)

        self.leyenda = ttk.Frame(self, style="Panel.TFrame")
        self.leyenda.pack(fill=tk.X, pady=(8, 0))
        self._actualizar_leyenda()

    def _actualizar_leyenda(self):
        for hijo in self.leyenda.winfo_children():
            hijo.destroy()
        elementos = []
        if self.rango_membresia is not None:
            elementos.append((self.etiqueta_membresia, self.color_membresia))
        elementos.append(("Asistencia", theme.CALENDARIO_ASISTENCIA))
        for texto, color in elementos:
            fila = ttk.Frame(self.leyenda, style="Panel.TFrame")
            fila.pack(fill=tk.X, pady=1)
            tk.Label(
                fila,
                text="  ",
                width=2,
                bg=color,
                relief=tk.FLAT,
                borderwidth=0,
            ).pack(side=tk.LEFT)
            ttk.Label(
                fila,
                text=texto,
                style="PanelSuave.TLabel",
            ).pack(side=tk.LEFT, padx=(4, 0))

    # --- Datos y navegación -----------------------------------------------

    def establecer_datos(self, membresia, dias_asistencia, mes_minimo, mes_maximo):
        """Actualiza la membresía actual, las asistencias y los límites.

        `membresia` es `(inicio, fin, etiqueta)` o `None` cuando el
        miembro no tiene una membresía vigente; en ese caso no se pinta
        ningún día de membresía.
        """
        if membresia is None:
            self.rango_membresia = None
        else:
            inicio, fin, etiqueta = membresia
            self.rango_membresia = (inicio, fin)
            self.etiqueta_membresia = etiqueta

        self.dias_asistencia = set()
        for texto in dias_asistencia:
            try:
                self.dias_asistencia.add(desde_texto(texto))
            except (TypeError, ValueError):
                continue

        self.mes_minimo = mes_minimo.replace(day=1)
        self.mes_maximo = mes_maximo.replace(day=1)
        if self.fecha_actual < self.mes_minimo:
            self.fecha_actual = self.mes_minimo
        elif self.fecha_actual > self.mes_maximo:
            self.fecha_actual = self.mes_maximo

        self._actualizar_leyenda()
        self.refrescar()

    def _mes_anterior(self):
        anterior = _mes_desplazado(self.fecha_actual, -1)
        if anterior >= self.mes_minimo:
            self.fecha_actual = anterior
            self.refrescar()

    def _mes_siguiente(self):
        siguiente = _mes_desplazado(self.fecha_actual, 1)
        if siguiente <= self.mes_maximo:
            self.fecha_actual = siguiente
            self.refrescar()

    # --- Pintado ----------------------------------------------------------

    def _en_membresia(self, fecha: date) -> bool:
        if self.rango_membresia is None:
            return False
        inicio, fin = self.rango_membresia
        return inicio <= fecha <= fin

    def _aspecto(self, fecha: date):
        """Devuelve (fondo, texto); la asistencia tiene prioridad."""
        if fecha in self.dias_asistencia:
            return theme.CALENDARIO_ASISTENCIA, theme.TEXTO
        if self._en_membresia(fecha):
            return self.color_membresia, theme.TEXTO
        if fecha == date.today():
            return theme.ACENTO_OSCERO, theme.TEXTO
        return theme.PANEL_CLARO, theme.TEXTO

    def refrescar(self):
        anio, mes = self.fecha_actual.year, self.fecha_actual.month
        self.etiqueta_mes.configure(text=f"{MESES[mes - 1]} {anio}")
        self._dias = calendar.monthcalendar(anio, mes)

        # `monthcalendar` usa filas 0..5, pero la rejilla reserva la fila 0
        # para los nombres de los días: cada semana se pinta una fila abajo.
        for indice, semana in enumerate(self._dias):
            for columna, dia in enumerate(semana):
                celda = self._celdas[(indice + 1, columna)]
                if dia == 0:
                    celda.configure(
                        text="",
                        bg=theme.PANEL,
                        highlightbackground=theme.PANEL,
                    )
                    continue
                fecha = date(anio, mes, dia)
                fondo, texto = self._aspecto(fecha)
                celda.configure(
                    text=str(dia),
                    bg=fondo,
                    fg=texto,
                    highlightbackground=(
                        theme.ACENTO if fecha == date.today() else theme.PANEL
                    ),
                    highlightcolor=theme.ACENTO,
                )

        # Limpia las filas sobrantes cuando el mes ocupa menos de 6 semanas.
        for fila in range(len(self._dias) + 1, 7):
            for columna in range(7):
                self._celdas[(fila, columna)].configure(
                    text="",
                    bg=theme.PANEL,
                    highlightbackground=theme.PANEL,
                )

        self.boton_anterior.configure(
            state=(
                tk.NORMAL
                if self.fecha_actual > self.mes_minimo
                else tk.DISABLED
            )
        )
        self.boton_siguiente.configure(
            state=(
                tk.NORMAL
                if self.fecha_actual < self.mes_maximo
                else tk.DISABLED
            )
        )
