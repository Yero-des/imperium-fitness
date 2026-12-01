"""Diálogo para editar solo el inicio y el fin de una membresía existente."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import MONEDA
from services import membership_service
from ui import theme
from ui.widgets.date_field import crear_campo_fecha


class DialogoFechasMembresia(tk.Toplevel):
    def __init__(self, master, membresia, al_guardar=None):
        super().__init__(master)
        self.membresia = membresia
        self.al_guardar = al_guardar or (lambda: None)
        self.title("Editar fechas de la membresía")
        self.resizable(False, False)
        self.transient(master)
        self.configure(bg=theme.FONDO)
        self.variable_inicio = tk.StringVar(value=membresia.fecha_inicio)
        self.variable_fin = tk.StringVar(value=membresia.fecha_fin)
        self._construir()
        self.grab_set()

    def _construir(self):
        ttk.Label(
            self,
            text=f"Miembro: {self.membresia.nombre_miembro}",
            style="Titulo.TLabel",
        ).pack(anchor=tk.W, padx=18, pady=(16, 6))
        tipo = self.membresia.tipo_nombre or "sin tipo"
        ttk.Label(
            self,
            text=(f"Membresía: {tipo}  ·  Precio pagado: "
                  f"{MONEDA} {self.membresia.precio_pagado:.2f}"),
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, padx=18, pady=(0, 14))

        marco = ttk.LabelFrame(self, text=" Fechas de la membresía ")
        marco.pack(fill=tk.X, padx=18, pady=4)

        ttk.Label(marco, text="Fecha de inicio:").grid(
            row=0, column=0, sticky=tk.W, padx=(14, 8), pady=10
        )
        marco_inicio, _ = crear_campo_fecha(marco, self.variable_inicio)
        marco_inicio.grid(row=0, column=1, sticky=tk.W, pady=10)

        ttk.Label(marco, text="Fecha de fin:").grid(
            row=1, column=0, sticky=tk.W, padx=(14, 8), pady=10
        )
        marco_fin, _ = crear_campo_fecha(marco, self.variable_fin)
        marco_fin.grid(row=1, column=1, sticky=tk.W, pady=10)

        ttk.Label(
            marco,
            text=("Formato: AAAA-MM-DD. Solo se modifican las fechas; el tipo "
                  "y el precio pagado no cambian."),
            style="Subtitulo.TLabel",
        ).grid(row=2, column=0, columnspan=2, sticky=tk.W, padx=14, pady=(0, 10))

        botones = ttk.Frame(self)
        botones.pack(fill=tk.X, padx=18, pady=(12, 16))
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side=tk.LEFT)
        ttk.Button(
            botones,
            text="Guardar cambios",
            style="Acento.TButton",
            command=self._guardar,
        ).pack(side=tk.RIGHT)

    def _guardar(self):
        try:
            membership_service.actualizar_fechas(
                self.membresia.id,
                self.variable_inicio.get(),
                self.variable_fin.get(),
            )
        except ValueError as error:
            messagebox.showerror("Datos inválidos", str(error), parent=self)
            return

        messagebox.showinfo(
            "Membresía actualizada",
            f"Se actualizaron las fechas de la membresía de "
            f"{self.membresia.nombre_miembro}.",
            parent=self,
        )
        self.al_guardar()
        self.destroy()
