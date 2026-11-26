"""Calendario para consultar vigencias de membresías y asistencias."""

import calendar

import tkinter as tk
from tkinter import ttk

from config.constants import MONEDA
from ui.widgets.calendar import Calendario
from ui.widgets.table import crear_tabla
from repositories import attendance_repository, membership_repository, member_repository
from utils.dates import (
    MESES,
    a_texto,
    formatear_fecha,
    formatear_fecha_hora,
    hoy,
)


class CalendarioView(ttk.Frame):
    def __init__(self, app, padre, id_miembro=None):
        super().__init__(padre)
        self.app = app
        self.id_miembro = id_miembro
        self._construir()
        self.seleccionar(hoy())

    def _construir(self):
        cabecera = ttk.Frame(self)
        cabecera.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(cabecera, text="Calendario de vigencias y asistencias",
                  style="Titulo.TLabel").pack(side=tk.LEFT)
        if self.id_miembro is not None:
            miembro = member_repository.obtener(self.id_miembro)
            ttk.Label(cabecera, text=f"Filtrado: {miembro.nombre_completo}",
                      style="Subtitulo.TLabel").pack(side=tk.LEFT, padx=16)
            ttk.Button(cabecera, text="Ver todos los miembros",
                       command=lambda: self.app.mostrar("calendario")).pack(
                side=tk.RIGHT)

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill=tk.BOTH, expand=True)

        izquierda = ttk.Frame(cuerpo, style="Panel.TFrame")
        izquierda.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        self.calendario = Calendario(
            izquierda, al_seleccionar=self._al_seleccionar
        )
        self.calendario.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)

        derecha = ttk.Frame(cuerpo, style="Panel.TFrame")
        derecha.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.etiqueta_dia = ttk.Label(derecha, style="PanelTitulo.TLabel")
        self.etiqueta_dia.pack(anchor=tk.W, padx=14, pady=(14, 2))
        self.etiqueta_vacia = ttk.Label(derecha, style="PanelSuave.TLabel")
        self.etiqueta_vacia.pack(anchor=tk.W, padx=14, pady=(0, 8))

        marco, self.tabla = crear_tabla(
            derecha,
            ("Evento", "Miembro", "Detalle"),
            (130, 210, 320),
            altura=14,
        )
        marco.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

    def seleccionar(self, fecha):
        self.calendario.seleccionar(fecha)
        self._refrescar_dia(fecha)
        self._resaltar_mes(fecha)

    def _al_seleccionar(self, fecha):
        self._refrescar_dia(fecha)
        self._resaltar_mes(fecha)

    def _resaltar_mes(self, fecha):
        _, cantidad_dias = calendar.monthrange(fecha.year, fecha.month)
        fechas_con_eventos = set()
        for dia in range(1, cantidad_dias + 1):
            dia_actual = fecha.replace(day=dia)
            texto = a_texto(dia_actual)
            if (membership_repository.listar_para_fecha(texto, self.id_miembro)
                    or attendance_repository.listar_por_fecha(texto, self.id_miembro)):
                fechas_con_eventos.add(dia_actual)
        self.calendario.establecer_eventos(fechas_con_eventos)

    def _refrescar_dia(self, fecha):
        self.etiqueta_dia.configure(
            text=f"{fecha.day:02d} de {MESES[fecha.month - 1]} de {fecha.year}"
        )
        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)

        texto_fecha = a_texto(fecha)
        for membresia in membership_repository.listar_para_fecha(
            texto_fecha, self.id_miembro
        ):
            self.tabla.insert(
                "", tk.END,
                values=(
                    "Membresía",
                    membresia.nombre_miembro,
                    f"{membresia.tipo_nombre or '-'} · fin "
                    f"{formatear_fecha(membresia.fecha_fin)} · "
                    f"{MONEDA} {membresia.precio_pagado:.2f}",
                ),
            )

        for asistencia in attendance_repository.listar_por_fecha(
            texto_fecha, self.id_miembro
        ):
            self.tabla.insert(
                "", tk.END,
                values=(
                    "Asistencia",
                    asistencia.nombre_miembro,
                    formatear_fecha_hora(asistencia.fecha_hora).split(" ")[-1],
                ),
            )

        cantidad = len(self.tabla.get_children())
        self.etiqueta_vacia.configure(
            text=("Sin eventos para esta fecha." if cantidad == 0
                  else f"{cantidad} evento(s) registrado(s).")
        )
