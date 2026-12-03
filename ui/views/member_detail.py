"""Detalle de un miembro: estado de membresía, check-in e historial."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import (
    ESTADO_FUTURA,
    ESTADO_SIN_MEMBRESIA,
    ESTADO_VENCIDO,
    ESTADO_VIGENTE,
    MONEDA,
)
from ui import theme
from ui.views.membership_dialog import DialogoMembresia
from ui.widgets.member_calendar import CalendarioMiembro
from ui.widgets.table import crear_tabla
from repositories import attendance_repository, membership_repository, member_repository
from services import attendance_service
from services.membership_service import obtener_vigente
from utils.dates import (
    a_texto,
    desde_texto,
    formatear_fecha,
    formatear_fecha_hora,
    hoy,
)


class DetalleMiembroView(ttk.Frame):
    def __init__(self, app, padre, id_miembro):
        super().__init__(padre)
        self.app = app
        self.id_miembro = id_miembro
        self.miembro = member_repository.obtener(id_miembro)
        self._construir()
        self.refrescar()

    def _construir(self):
        ttk.Label(self, text="Detalle del miembro",
                  style="Titulo.TLabel").pack(anchor=tk.W, pady=(0, 12))

        datos = ttk.Frame(self, style="Panel.TFrame")
        datos.pack(fill=tk.X, pady=(0, 10))
        self.etiqueta_nombre = ttk.Label(datos, style="PanelTitulo.TLabel")
        self.etiqueta_nombre.pack(anchor=tk.W, padx=16, pady=(12, 2))
        self.etiqueta_datos = ttk.Label(datos, style="PanelSuave.TLabel")
        self.etiqueta_datos.pack(anchor=tk.W, padx=16, pady=(0, 6))
        self.etiqueta_anotaciones = ttk.Label(
            datos, style="PanelSuave.TLabel", wraplength=900, justify=tk.LEFT
        )
        self.etiqueta_estado = ttk.Label(datos, style="PanelEstado.TLabel")
        self.etiqueta_estado.pack(anchor=tk.W, padx=16, pady=(0, 14))

        acciones = ttk.Frame(self)
        acciones.pack(fill=tk.X, pady=(0, 12))
        self.boton_asistencia = ttk.Button(
            acciones, text="Marcar asistencia", style="Acento.TButton",
            command=self._marcar_asistencia,
        )
        self.boton_asistencia.pack(side=tk.LEFT, padx=(0, 6))
        self.boton_membresia = ttk.Button(
            acciones, text="Nueva membresía", command=self._nueva_membresia
        )
        self.boton_membresia.pack(side=tk.LEFT, padx=6)
        ttk.Button(acciones, text="Editar datos",
                   command=self._editar).pack(side=tk.LEFT, padx=6)
        ttk.Button(acciones, text="Eliminar miembro", style="Peligro.TButton",
                   command=self._eliminar).pack(side=tk.LEFT, padx=6)
        ttk.Button(acciones, text="Volver",
                   command=lambda: self.app.mostrar("inicio")).pack(side=tk.RIGHT)

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill=tk.BOTH, expand=True)
        cuerpo.grid_columnconfigure(0, weight=7, uniform="detalle")
        cuerpo.grid_columnconfigure(1, weight=3, uniform="detalle")
        cuerpo.grid_rowconfigure(0, weight=1)

        cuaderno = ttk.Notebook(cuerpo)
        cuaderno.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        pestana_membresias = ttk.Frame(cuaderno)
        marco, self.tabla_membresias = crear_tabla(
            pestana_membresias,
            ("Tipo", "Inicio", "Fin", "Precio pagado", "Estado"),
            (200, 130, 130, 140, 120),
            altura=8,
        )
        marco.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        cuaderno.add(pestana_membresias, text="Membresías")

        pestana_asistencias = ttk.Frame(cuaderno)
        marco_asistencias, self.tabla_asistencias = crear_tabla(
            pestana_asistencias,
            ("Fecha y hora", "Miembro"),
            (240, 300),
            altura=8,
        )
        marco_asistencias.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        cuaderno.add(pestana_asistencias, text="Asistencias")

        panel_calendario = ttk.Frame(cuerpo, style="Panel.TFrame")
        panel_calendario.grid(row=0, column=1, sticky="nsew")
        ttk.Label(
            panel_calendario, text="Calendario", style="PanelTitulo.TLabel"
        ).pack(anchor=tk.W, padx=12, pady=(12, 2))
        ttk.Label(
            panel_calendario,
            text="Membresía actual y asistencias",
            style="PanelSuave.TLabel",
        ).pack(anchor=tk.W, padx=12, pady=(0, 8))
        self.calendario = CalendarioMiembro(panel_calendario)
        self.calendario.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        self.cuaderno = cuaderno
        self.pestana_asistencias = pestana_asistencias

    def refrescar(self):
        self.miembro = member_repository.obtener(self.id_miembro)
        fecha_actual = a_texto(hoy())
        self.etiqueta_nombre.configure(text=self.miembro.nombre_completo)
        celular = self.miembro.celular or "no registrado"
        self.etiqueta_datos.configure(
            text=(f"Celular: {celular}    |    "
                  f"Tipo: {self.miembro.tipo.capitalize()}")
        )

        anotaciones = (self.miembro.anotaciones or "").strip()
        if anotaciones:
            self.etiqueta_anotaciones.configure(
                text=f"Anotaciones: {anotaciones}"
            )
            self.etiqueta_anotaciones.pack(
                before=self.etiqueta_estado,
                anchor=tk.W,
                padx=16,
                pady=(0, 6),
            )
        else:
            self.etiqueta_anotaciones.pack_forget()

        vigente = obtener_vigente(self.miembro.id)
        futura = membership_repository.obtener_futura(self.miembro.id, fecha_actual)
        if vigente is not None:
            estado = (f"{ESTADO_VIGENTE} hasta el "
                      f"{formatear_fecha(vigente.fecha_fin)} "
                      f"({vigente.tipo_nombre})")
            color = theme.VERDE
        elif futura is not None:
            estado = (f"{ESTADO_FUTURA} desde el "
                      f"{formatear_fecha(futura.fecha_inicio)} "
                      f"({futura.tipo_nombre})")
            color = theme.ACENTO
        elif membership_repository.tiene_alguna(self.miembro.id):
            estado = ESTADO_VENCIDO
            color = theme.ROJO
        else:
            estado = ESTADO_SIN_MEMBRESIA
            color = theme.TEXTO_SUAVE
        self.etiqueta_estado.configure(text=estado, foreground=color)

        ya_registro = attendance_repository.ya_registro_hoy(
            self.miembro.id, fecha_actual
        )
        self.boton_asistencia.configure(
            state=(
                tk.NORMAL
                if vigente is not None and not ya_registro
                else tk.DISABLED
            )
        )
        self.boton_membresia.configure(
            state=tk.DISABLED if futura is not None else tk.NORMAL
        )

        membresias = membership_repository.listar_por_miembro(self.miembro.id)
        asistencias = attendance_repository.listar_por_miembro(self.miembro.id)

        for tabla in (self.tabla_membresias, self.tabla_asistencias):
            for elemento in tabla.get_children():
                tabla.delete(elemento)

        for membresia in membresias:
            if membresia.fecha_inicio > fecha_actual:
                estado_membresia = ESTADO_FUTURA
            elif membresia.vigente_en(fecha_actual):
                estado_membresia = ESTADO_VIGENTE
            else:
                estado_membresia = ESTADO_VENCIDO
            self.tabla_membresias.insert(
                "", tk.END,
                values=(
                    membresia.tipo_nombre or "-",
                    formatear_fecha(membresia.fecha_inicio),
                    formatear_fecha(membresia.fecha_fin),
                    f"{MONEDA} {membresia.precio_pagado:.2f}",
                    estado_membresia,
                ),
            )

        for asistencia in asistencias:
            self.tabla_asistencias.insert(
                "", tk.END,
                values=(
                    formatear_fecha_hora(asistencia.fecha_hora),
                    asistencia.nombre_miembro,
                ),
            )

        self._actualizar_calendario(membresias, vigente)

    def _actualizar_calendario(self, membresias, vigente):
        """Recalcula los rangos y muestra el calendario del miembro."""
        hoy_mes = hoy().replace(day=1)
        rangos = []
        for membresia in membresias:
            try:
                inicio = desde_texto(membresia.fecha_inicio)
                fin = desde_texto(membresia.fecha_fin)
            except (TypeError, ValueError):
                continue
            rangos.append((inicio, fin))

        if rangos:
            inicios = [inicio.replace(day=1) for inicio, _ in rangos]
            fines = [fin.replace(day=1) for _, fin in rangos]
            minimo = min(inicios + [hoy_mes])
            maximo = max(fines + [hoy_mes])
        else:
            minimo = maximo = hoy_mes

        actual = None
        if vigente is not None:
            try:
                inicio = desde_texto(vigente.fecha_inicio)
                fin = desde_texto(vigente.fecha_fin)
            except (TypeError, ValueError):
                pass
            else:
                actual = (
                    inicio,
                    fin,
                    vigente.tipo_nombre or "Membresía",
                )

        self.calendario.establecer_datos(
            actual,
            attendance_repository.fechas_por_miembro(self.miembro.id),
            minimo,
            maximo,
        )

    def _marcar_asistencia(self):
        resultado = attendance_service.registrar_checkin(self.miembro.id)
        self.refrescar()
        self.cuaderno.select(self.pestana_asistencias)
        if resultado.exito:
            messagebox.showinfo("Check-in", resultado.mensaje, parent=self)
        else:
            messagebox.showerror("Acceso denegado", resultado.mensaje, parent=self)

    def _nueva_membresia(self):
        DialogoMembresia(
            self.winfo_toplevel(), self.miembro, al_guardar=self.refrescar
        )

    def _editar(self):
        self.app.mostrar("alta", id_miembro=self.miembro.id)

    def _eliminar(self):
        confirmado = messagebox.askyesno(
            "Eliminar miembro",
            f"¿Eliminar a {self.miembro.nombre_completo} y todos sus registros "
            "(membresías y asistencias)? Esta acción no se puede deshacer.",
            parent=self,
        )
        if not confirmado:
            return
        member_repository.eliminar(self.miembro.id)
        messagebox.showinfo(
            "Imperium Fitness",
            "Miembro y sus registros eliminados correctamente.",
            parent=self,
        )
        self.app.mostrar("inicio")
