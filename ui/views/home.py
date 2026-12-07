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
        self._filas = None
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
            self, text=" Buscar por cualquier columna (miembro, celular, tipo, estado, asistencia, fechas) "
        )
        buscador.pack(fill=tk.X, pady=(0, 12))
        ttk.Label(buscador, text="Buscar:").pack(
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

    def _cargar_filas(self):
        """Consulta la BD una sola vez y guarda las filas listas para filtrar."""
        fecha = a_texto(hoy())
        asistentes_hoy = attendance_repository.ids_con_asistencia(fecha)
        vigentes = membership_repository.vigentes_por_miembro(fecha)
        ultimas = membership_repository.ultimas_por_miembro()

        filas = []
        for miembro in member_repository.listar():
            membresia = vigentes.get(miembro.id)
            ultima = ultimas.get(miembro.id)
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
            inicio_texto = formatear_fecha(ultima.fecha_inicio) if ultima else ""
            fin_texto = formatear_fecha(ultima.fecha_fin) if ultima else ""
            asistencia_texto = (
                "asistio asistió si sí hoy" if con_asistencia else "no pendiente"
            )
            filas.append(
                {
                    "iid": str(miembro.id),
                    "valores": (
                        miembro.nombre_completo,
                        miembro.celular or "-",
                        miembro.tipo.capitalize(),
                        estado,
                        CHECK_ASISTENCIA if con_asistencia else SIN_ASISTENCIA,
                        ultima_texto,
                    ),
                    "claves": {
                        "Miembro": miembro.nombre_completo.casefold(),
                        "Celular": miembro.celular or "",
                        "Tipo": miembro.tipo,
                        "Estado": estado,
                        "Asistencia": "1" if con_asistencia else "0",
                        "Última membresía": ultima.fecha_inicio if ultima else "",
                    },
                    "vigente": membresia is not None,
                    "busqueda": (
                        miembro.nombre_completo.casefold(),
                        (miembro.celular or "").casefold(),
                        miembro.tipo.casefold(),
                        estado.casefold(),
                        asistencia_texto.casefold(),
                        (ultima.fecha_inicio if ultima else "").casefold(),
                        (ultima.fecha_fin if ultima else "").casefold(),
                        inicio_texto.casefold(),
                        fin_texto.casefold(),
                        ultima_texto.casefold(),
                    ),
                }
            )
        self._filas = filas

    def refrescar(self):
        if self._filas is None:
            self._cargar_filas()

        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)
        self._claves_orden.clear()

        termino = self.variable.get().strip().casefold()
        vigentes = 0
        mostrados = 0

        for fila in self._filas:
            if termino and not any(termino in campo for campo in fila["busqueda"]):
                continue

            if fila["vigente"]:
                vigentes += 1
            mostrados += 1
            iid = fila["iid"]
            self._claves_orden[iid] = fila["claves"]
            self.tabla.insert("", tk.END, iid=iid, values=fila["valores"])

        total = len(self._filas)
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
