"""Panel con todas las membresías registradas."""

import json
import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import (
    ESTADO_FUTURA,
    ESTADO_VENCIDO,
    ESTADO_VIGENTE,
    MONEDA,
)
from repositories import membership_repository, preference_repository
from ui.views.membership_dates import DialogoFechasMembresia
from ui.widgets.table import crear_tabla, habilitar_ordenamiento
from utils.dates import a_texto, formatear_fecha, hoy
from utils.membership_code import clave_orden_codigo

CLAVE_ORDEN = "orden_tabla_membresias"


def _orden_guardado():
    try:
        datos = json.loads(preference_repository.obtener(CLAVE_ORDEN, "{}"))
    except (TypeError, ValueError):
        return None, True
    return datos.get("columna"), bool(datos.get("ascendente", True))


class MembresiasView(ttk.Frame):
    def __init__(self, app, padre):
        super().__init__(padre)
        self.app = app
        self._membresias = {}
        self._construir()
        self.refrescar()

    def _construir(self):
        cabecera = ttk.Frame(self)
        cabecera.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(cabecera, text="Membresías",
                  style="Titulo.TLabel").pack(side=tk.LEFT)
        self.etiqueta_resumen = ttk.Label(cabecera, style="Subtitulo.TLabel")
        self.etiqueta_resumen.pack(side=tk.RIGHT, pady=8)

        buscador = ttk.LabelFrame(
            self, text=" Buscar por miembro, tipo de membresía o código "
        )
        buscador.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(buscador, text="Membresía:").pack(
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
            ("Código", "Miembro", "Tipo", "Inicio", "Fin", "Precio pagado", "Estado"),
            (90, 230, 170, 105, 105, 130, 105),
            altura=15,
        )
        marco.pack(fill=tk.BOTH, expand=True)
        self.tabla.bind("<Double-1>", self._doble_clic)
        self._claves_orden = {}
        columna, ascendente = _orden_guardado()
        self._aplicar_orden = habilitar_ordenamiento(
            self.tabla,
            obtener_clave=lambda iid, columna: self._claves_orden.get(iid, {}).get(
                columna, ""
            ),
            estado_inicial=(columna, ascendente),
            guardar_orden=self._guardar_orden,
        )

        acciones = ttk.Frame(self)
        acciones.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(acciones, text="Editar fechas",
                   command=self._editar_fechas).pack(side=tk.LEFT)
        ttk.Button(acciones, text="Eliminar membresía", style="Peligro.TButton",
                   command=self._eliminar).pack(side=tk.LEFT, padx=6)
        ttk.Button(acciones, text="Ver detalle", style="Acento.TButton",
                   command=self._ver_detalle).pack(side=tk.RIGHT)

    def refrescar(self):
        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)
        self._claves_orden.clear()
        self._membresias.clear()

        termino = self.variable.get().strip()
        membresias = (
            membership_repository.buscar(termino)
            if termino
            else membership_repository.listar()
        )
        fecha = a_texto(hoy())
        vigentes = 0

        for membresia in membresias:
            if membresia.fecha_inicio <= fecha <= membresia.fecha_fin:
                estado = ESTADO_VIGENTE
                vigentes += 1
            elif fecha < membresia.fecha_inicio:
                estado = ESTADO_FUTURA
            else:
                estado = ESTADO_VENCIDO

            iid = str(membresia.id)
            self._membresias[iid] = membresia
            self._claves_orden[iid] = {
                "Código": clave_orden_codigo(membresia.codigo),
                "Miembro": membresia.nombre_miembro.casefold(),
                "Tipo": membresia.tipo_nombre.casefold(),
                "Inicio": membresia.fecha_inicio,
                "Fin": membresia.fecha_fin,
                "Precio pagado": membresia.precio_pagado,
                "Estado": estado,
            }
            self.tabla.insert(
                "", tk.END, iid=iid,
                values=(
                    membresia.codigo or "-",
                    membresia.nombre_miembro,
                    membresia.tipo_nombre or "-",
                    formatear_fecha(membresia.fecha_inicio),
                    formatear_fecha(membresia.fecha_fin),
                    f"{MONEDA} {membresia.precio_pagado:.2f}",
                    estado,
                ),
            )

        self.etiqueta_resumen.configure(
            text=f"{len(membresias)} membresías  •  {vigentes} vigentes hoy"
        )
        self._aplicar_orden()

    def _guardar_orden(self, columna, ascendente):
        preference_repository.guardar(
            CLAVE_ORDEN,
            json.dumps({"columna": columna, "ascendente": ascendente}),
        )

    def _limpiar(self):
        self.variable.set("")

    def _seleccionada(self):
        seleccion = self.tabla.selection()
        if not seleccion:
            messagebox.showinfo(
                "Imperium Fitness",
                "Seleccione una membresía de la lista.",
                parent=self,
            )
            return None
        return self._membresias.get(seleccion[0])

    def _ver_detalle(self):
        membresia = self._seleccionada()
        if membresia is not None:
            self.app.mostrar("detalle", id_miembro=membresia.id_miembro)

    def _doble_clic(self, evento):
        self._ver_detalle()

    def _editar_fechas(self):
        membresia = self._seleccionada()
        if membresia is None:
            return
        DialogoFechasMembresia(
            self.winfo_toplevel(), membresia, al_guardar=self.refrescar
        )

    def _eliminar(self):
        membresia = self._seleccionada()
        if membresia is None:
            return
        confirmado = messagebox.askyesno(
            "Eliminar membresía",
            f"¿Eliminar la membresía {membresia.codigo or ''} "
            f"'{membresia.tipo_nombre or 'sin tipo'}' de "
            f"{membresia.nombre_miembro} "
            f"({formatear_fecha(membresia.fecha_inicio)} - "
            f"{formatear_fecha(membresia.fecha_fin)})? "
            "Esta acción no se puede deshacer.",
            parent=self,
        )
        if not confirmado:
            return
        membership_repository.eliminar(membresia.id)
        messagebox.showinfo(
            "Imperium Fitness",
            "Membresía eliminada correctamente.",
            parent=self,
        )
        self.refrescar()
