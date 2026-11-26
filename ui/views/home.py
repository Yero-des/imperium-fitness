"""Pantalla principal: búsqueda por nombre completo y listado de miembros."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import ESTADO_SIN_MEMBRESIA, ESTADO_VENCIDO, ESTADO_VIGENTE
from repositories import member_repository, membership_repository
from services.membership_service import obtener_vigente
from ui.widgets.table import crear_tabla
from utils.dates import a_texto, hoy


class InicioView(ttk.Frame):
    def __init__(self, app, padre):
        super().__init__(padre)
        self.app = app
        self._construir()
        self.refrescar()

    def _construir(self):
        cabecera = ttk.Frame(self)
        cabecera.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(cabecera, text="Búsqueda de miembros",
                  style="Titulo.TLabel").pack(side=tk.LEFT)
        self.etiqueta_resumen = ttk.Label(cabecera, style="Subtitulo.TLabel")
        self.etiqueta_resumen.pack(side=tk.RIGHT, pady=8)

        buscador = ttk.LabelFrame(
            self, text=" Buscar por nombre y apellido completo o celular "
        )
        buscador.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(buscador, text="Miembro:").pack(
            side=tk.LEFT, padx=(12, 6), pady=12
        )
        self.variable = tk.StringVar()
        ttk.Entry(buscador, textvariable=self.variable, width=48).pack(
            side=tk.LEFT, fill=tk.X, expand=True, pady=12
        )
        ttk.Button(buscador, text="Limpiar", command=self._limpiar).pack(
            side=tk.LEFT, padx=6, pady=12
        )
        self.variable.trace_add("write", lambda *_: self.refrescar())

        marco, self.tabla = crear_tabla(
            self,
            ("Miembro", "Celular", "Tipo", "Estado"),
            (340, 150, 120, 150),
            altura=15,
        )
        marco.pack(fill=tk.BOTH, expand=True)
        self.tabla.bind("<Double-1>", self._doble_clic)

        acciones = ttk.Frame(self)
        acciones.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(acciones, text="Ver detalle", style="Acento.TButton",
                   command=self._ver_detalle).pack(side=tk.RIGHT)

    def refrescar(self):
        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)

        termino = self.variable.get().strip()
        miembros = (
            member_repository.buscar(termino) if termino else member_repository.listar()
        )
        fecha = a_texto(hoy())
        vigentes = 0

        for miembro in miembros:
            membresia = obtener_vigente(miembro.id, fecha)
            if membresia is not None:
                estado = ESTADO_VIGENTE
                vigentes += 1
            elif membership_repository.tiene_alguna(miembro.id):
                estado = ESTADO_VENCIDO
            else:
                estado = ESTADO_SIN_MEMBRESIA

            self.tabla.insert(
                "", tk.END, iid=str(miembro.id),
                values=(
                    miembro.nombre_completo,
                    miembro.celular or "-",
                    miembro.tipo.capitalize(),
                    estado,
                ),
            )

        self.etiqueta_resumen.configure(
            text=f"{len(miembros)} miembros  •  {vigentes} vigentes hoy"
        )

    def _limpiar(self):
        self.variable.set("")

    def _ver_detalle(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showinfo(
                "Imperium Fitness",
                "Seleccione un miembro de la lista.",
                parent=self,
            )
            return
        self._ir_a_detalle(int(seleccion[0]))

    def _doble_clic(self, evento):
        self._ver_detalle()

    def _ir_a_detalle(self, id_miembro):
        self.app.mostrar("detalle", id_miembro=id_miembro)
