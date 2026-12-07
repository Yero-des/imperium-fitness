"""Pantalla principal: búsqueda por nombre completo y listado de miembros."""

import json
import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import (
    ESTADO_FUTURA,
    ESTADO_SIN_MEMBRESIA,
    ESTADO_VENCIDO,
    ESTADO_VIGENTE,
    MONEDA,
)
from repositories import (
    attendance_repository,
    member_repository,
    membership_repository,
    preference_repository,
)
from services.membership_service import obtener_vigente
from ui.widgets.table import crear_tabla, habilitar_ordenamiento
from utils.dates import a_texto, formatear_fecha, hoy

CLAVE_ORDEN = "orden_tabla_miembros"
CHECK_ASISTENCIA = "✓"
SIN_ASISTENCIA = ""


def _orden_guardado():
    try:
        datos = json.loads(preference_repository.obtener(CLAVE_ORDEN, "{}"))
    except (TypeError, ValueError):
        return None, True
    return datos.get("columna"), bool(datos.get("ascendente", True))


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
            self, text=" Buscar por cualquier dato (nombre, celular, tipo, estado, fecha) "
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
            (
                "Miembro", "Celular", "Tipo", "Estado", "Asistencia",
                "Última membresía",
            ),
            (270, 130, 100, 120, 100, 220),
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
        ttk.Button(acciones, text="Ver detalle", style="Acento.TButton",
                   command=self._ver_detalle).pack(side=tk.RIGHT)

    def refrescar(self):
        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)
        self._claves_orden.clear()

        termino = self.variable.get().strip().casefold()
        miembros = member_repository.listar()
        fecha = a_texto(hoy())
        asistentes_hoy = attendance_repository.ids_con_asistencia(fecha)
        vigentes = 0
        mostrados = 0

        for miembro in miembros:
            membresia = obtener_vigente(miembro.id, fecha)
            ultima = membership_repository.obtener_ultima(miembro.id)
            if membresia is not None:
                estado = ESTADO_VIGENTE
            elif ultima is not None:
                estado = (
                    ESTADO_FUTURA
                    if ultima.fecha_inicio > fecha
                    else ESTADO_VENCIDO
                )
            else:
                estado = ESTADO_SIN_MEMBRESIA

            con_asistencia = miembro.id in asistentes_hoy
            ultima_texto = (
                f"{formatear_fecha(ultima.fecha_inicio)} - "
                f"{formatear_fecha(ultima.fecha_fin)}"
                if ultima is not None
                else "-"
            )

            if termino:
                asistencia_texto = "asistio asistió si sí hoy" if con_asistencia else "no pendiente"
                campos = [
                    miembro.nombre_completo,
                    miembro.celular or "",
                    miembro.tipo,
                    estado,
                    asistencia_texto,
                    ultima_texto,
                    ultima.fecha_inicio if ultima else "",
                    ultima.fecha_fin if ultima else "",
                    formatear_fecha(ultima.fecha_inicio) if ultima else "",
                    formatear_fecha(ultima.fecha_fin) if ultima else "",
                ]
                if not any(termino in str(campo).casefold() for campo in campos):
                    continue

            if membresia is not None:
                vigentes += 1
            mostrados += 1
            iid = str(miembro.id)
            self._claves_orden[iid] = {
                "Miembro": miembro.nombre_completo.casefold(),
                "Celular": miembro.celular or "",
                "Tipo": miembro.tipo,
                "Estado": estado,
                "Asistencia": "1" if con_asistencia else "0",
                "Última membresía": ultima.fecha_inicio if ultima else "",
            }
            self.tabla.insert(
                "", tk.END, iid=iid,
                values=(
                    miembro.nombre_completo,
                    miembro.celular or "-",
                    miembro.tipo.capitalize(),
                    estado,
                    CHECK_ASISTENCIA if con_asistencia else SIN_ASISTENCIA,
                    ultima_texto,
                ),
            )

        total = len(miembros)
        if termino:
            texto = f"{mostrados} de {total} miembros  •  {vigentes} vigentes hoy"
        else:
            texto = f"{total} miembros  •  {vigentes} vigentes hoy"
        self.etiqueta_resumen.configure(text=texto)
        self._aplicar_orden()

    def _guardar_orden(self, columna, ascendente):
        preference_repository.guardar(
            CLAVE_ORDEN,
            json.dumps({"columna": columna, "ascendente": ascendente}),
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
