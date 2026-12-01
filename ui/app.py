"""Ventana principal y navegación entre pantallas."""

import tkinter as tk
from tkinter import messagebox, ttk

from database.schema import inicializar
from config.constants import NOMBRE_APLICACION, RUTA_ICONO, VERSION
from ui import theme
from ui.views.member_form import AltaMiembroView
from ui.views.calendar import CalendarioView
from ui.views.member_detail import DetalleMiembroView
from ui.views.home import InicioView
from ui.views.memberships import MembresiasView
from ui.views.membership_types import TiposMembresiaView
from repositories import member_repository
from utils.dates import MESES, hoy


class App(tk.Tk):
    def __init__(self):
        inicializar()
        super().__init__()
        self.title(f"{NOMBRE_APLICACION} v{VERSION}")
        self.geometry("1160x740")
        self.minsize(1000, 640)
        if RUTA_ICONO.exists():
            try:
                self.iconbitmap(str(RUTA_ICONO))
            except tk.TclError:
                pass
        theme.aplicar(self)

        self._construir_barra()
        self.contenedor = ttk.Frame(self)
        self.contenedor.pack(fill=tk.BOTH, expand=True, padx=14, pady=(6, 14))
        self.vista_actual = None
        self.mostrar("inicio")

    def _construir_barra(self):
        barra = ttk.Frame(self, style="Panel.TFrame")
        barra.pack(fill=tk.X, side=tk.TOP)
        ttk.Label(barra, text="IMPERIUM  FITNESS",
                  style="Titulo.TLabel").pack(side=tk.LEFT, padx=(18, 28), pady=10)

        destinos = (
            ("Inicio", "inicio"),
            ("Membresías", "membresias"),
            ("Nuevo miembro", "alta"),
            ("Tipos de membresía", "tipos"),
        )
        for texto, nombre in destinos:
            ttk.Button(
                barra, text=texto,
                command=lambda destino=nombre: self.mostrar(destino),
            ).pack(side=tk.LEFT, padx=3)

        fecha = hoy()
        ttk.Label(
            barra,
            text=f"{fecha.day:02d} {MESES[fecha.month - 1]} {fecha.year}",
            style="PanelSuave.TLabel",
        ).pack(side=tk.RIGHT, padx=18)

    def mostrar(self, nombre, **datos):
        if nombre == "detalle" and member_repository.obtener(
            datos.get("id_miembro")
        ) is None:
            messagebox.showwarning(
                NOMBRE_APLICACION, "El miembro ya no existe."
            )
            nombre, datos = "inicio", {}

        clases = {
            "inicio": InicioView,
            "membresias": MembresiasView,
            "alta": AltaMiembroView,
            "detalle": DetalleMiembroView,
            "calendario": CalendarioView,
            "tipos": TiposMembresiaView,
        }
        if self.vista_actual is not None:
            self.vista_actual.destroy()
        self.vista_actual = clases[nombre](self, self.contenedor, **datos)
        self.vista_actual.pack(fill=tk.BOTH, expand=True)
