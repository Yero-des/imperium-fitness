"""Calendario mensual construido con botones tk, sin dependencias externas."""

import calendar
from datetime import date

import tkinter as tk
from tkinter import ttk

from ui import theme
from utils.dates import DIAS_SEMANA, MESES


class Calendario(ttk.Frame):
    def __init__(self, master, al_seleccionar=None):
        super().__init__(master, style="Panel.TFrame")
        self.al_seleccionar = al_seleccionar or (lambda fecha: None)
        hoy = date.today()
        self.fecha_actual = hoy.replace(day=1)
        self.seleccionada = hoy
        self.dias_con_evento = set()
        self._dias = []
        self._botones = {}
        self._construir()
        self.refrescar()

    def _construir(self):
        cabecera = ttk.Frame(self, style="Panel.TFrame")
        cabecera.pack(fill=tk.X, pady=(0, 10))
        ttk.Button(cabecera, text="◀", width=3,
                   command=self._mes_anterior).pack(side=tk.LEFT)
        self.etiqueta_mes = ttk.Label(
            cabecera, style="PanelTitulo.TLabel", anchor=tk.CENTER
        )
        self.etiqueta_mes.pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(cabecera, text="▶", width=3,
                   command=self._mes_siguiente).pack(side=tk.RIGHT)

        rejilla = ttk.Frame(self, style="Panel.TFrame")
        rejilla.pack(fill=tk.BOTH, expand=True)
        for columna, nombre in enumerate(DIAS_SEMANA):
            ttk.Label(rejilla, text=nombre, style="PanelSuave.TLabel",
                      anchor=tk.CENTER).grid(row=0, column=columna, sticky="nsew", pady=4)
        for fila in range(1, 7):
            rejilla.grid_rowconfigure(fila, weight=1)
            for columna in range(7):
                boton = tk.Button(
                    rejilla, text="", width=3, relief="flat", borderwidth=0,
                    bg=theme.PANEL_CLARO, fg=theme.TEXTO,
                    activebackground=theme.ACENTO_OSCERO, activeforeground=theme.TEXTO,
                    font=("Segoe UI", 10, "bold"),
                    command=lambda f=fila, c=columna: self._clic_dia(f, c),
                )
                boton.grid(row=fila, column=columna, sticky="nsew", padx=2, pady=2)
                self._botones[(fila, columna)] = boton
        for columna in range(7):
            rejilla.grid_columnconfigure(columna, weight=1)

    def seleccionar(self, fecha):
        self.seleccionada = fecha
        self.fecha_actual = fecha.replace(day=1)
        self.refrescar()

    def establecer_eventos(self, fechas):
        self.dias_con_evento = set(fechas)
        self.refrescar()

    def refrescar(self):
        anio, mes = self.fecha_actual.year, self.fecha_actual.month
        self.etiqueta_mes.configure(text=f"{MESES[mes - 1]} {anio}")
        self._dias = calendar.monthcalendar(anio, mes)
        # La fila 0 de la rejilla es la cabecera: cada semana va una fila abajo.
        for indice, semana in enumerate(self._dias):
            for columna, dia in enumerate(semana):
                boton = self._botones[(indice + 1, columna)]
                if dia == 0:
                    boton.configure(text="", state=tk.DISABLED, bg=theme.PANEL)
                    continue
                fecha = date(anio, mes, dia)
                color, texto = self._color(fecha)
                boton.configure(text=str(dia), state=tk.NORMAL, bg=color, fg=texto)
        for fila in range(len(self._dias) + 1, 7):
            for columna in range(7):
                self._botones[(fila, columna)].configure(
                    text="", state=tk.DISABLED, bg=theme.PANEL
                )

    def _color(self, fecha):
        if fecha == self.seleccionada:
            return theme.ACENTO, "#111111"
        if fecha in self.dias_con_evento:
            return theme.VERDE_OSCURO, theme.TEXTO
        if fecha == date.today():
            return theme.ACENTO_OSCERO, theme.TEXTO
        return theme.PANEL_CLARO, theme.TEXTO

    def _clic_dia(self, fila, columna):
        dia = self._dias[fila - 1][columna] if fila - 1 < len(self._dias) else 0
        if not dia:
            return
        self.seleccionada = date(
            self.fecha_actual.year, self.fecha_actual.month, dia
        )
        self.refrescar()
        self.al_seleccionar(self.seleccionada)

    def _mes_anterior(self):
        mes = self.fecha_actual.month - 1
        anio = self.fecha_actual.year
        if mes == 0:
            mes, anio = 12, anio - 1
        self.fecha_actual = date(anio, mes, 1)
        self.refrescar()

    def _mes_siguiente(self):
        mes = self.fecha_actual.month + 1
        anio = self.fecha_actual.year
        if mes == 13:
            mes, anio = 1, anio + 1
        self.fecha_actual = date(anio, mes, 1)
        self.refrescar()
