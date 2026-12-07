"""Panel con todas las membresías registradas, paginado por mes y año."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import (
    ESTADO_FUTURA,
    ESTADO_VENCIDO,
    ESTADO_VIGENTE,
    MONEDA,
)
from repositories import membership_repository
from ui.views.membership_dates import DialogoFechasMembresia
from ui.widgets.table import crear_tabla
from utils.dates import MESES, a_texto, desde_texto, formatear_fecha, hoy
from utils.membership_code import clave_orden_codigo, periodo_codigo


def _periodo(membresia):
    """Devuelve (año, mes) según la fecha de inicio de la membresía."""
    try:
        fecha = desde_texto(membresia.fecha_inicio)
    except (TypeError, ValueError):
        return periodo_codigo(membresia.codigo) or (hoy().year, hoy().month)
    return (fecha.year, fecha.month)


def _clave_orden(membresia):
    """Clave numérica para ordenar por código: año, mes y secuencia."""
    anio, mes, secuencia = clave_orden_codigo(membresia.codigo)
    if anio == 9999:
        anio, mes = _periodo(membresia)
        return (anio % 100, mes, 0)
    return (anio, mes, secuencia)


def _meses_entre(inicio, fin):
    """Genera todos los (año, mes) desde `inicio` hasta `fin`."""
    anio, mes = inicio
    while (anio, mes) <= fin:
        yield (anio, mes)
        mes += 1
        if mes > 12:
            anio += 1
            mes = 1


def _etiqueta_periodo(periodo):
    anio, mes = periodo
    return f"{MESES[mes - 1]} {anio}"


def _cantidad(total, singular, plural):
    return f"{total} {singular if total == 1 else plural}"


def _coincide_membresia(membresia, termino, estado):
    """Indica si la membresía coincide con el término buscado."""
    termino = termino.casefold().strip()
    if not termino:
        return True

    campos = [
        membresia.codigo or "",
        membresia.nombre_miembro,
        membresia.tipo_nombre or "",
        formatear_fecha(membresia.fecha_inicio),
        formatear_fecha(membresia.fecha_fin),
        membresia.fecha_inicio,
        membresia.fecha_fin,
        estado,
    ]
    if any(termino in str(campo).casefold() for campo in campos):
        return True

    # Precio: reconoce únicamente el número (ej. "60", "60.00", "60,00").
    numero = termino.replace(",", ".").replace("s/", "").strip()
    compacto = numero.replace(".", "").replace(" ", "")
    if compacto.isdigit():
        precio = membresia.precio_pagado or 0.0
        candidatos = {
            f"{precio:.2f}",
            f"{precio:.0f}",
            str(precio),
        }
        # También acepta coincidencia por prefijo/contención del número.
        if any(numero in candidato for candidato in candidatos):
            return True
        try:
            return float(numero) == float(precio)
        except ValueError:
            return False
    return False


class MembresiasView(ttk.Frame):
    def __init__(self, app, padre):
        super().__init__(padre)
        self.app = app
        self._membresias = {}
        self._resultados = []
        self._periodos = []
        self._indice_periodo = None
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
            self, text=" Buscar por cualquier dato (el precio se busca solo por número) "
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
            altura=13,
        )
        marco.pack(fill=tk.BOTH, expand=True)
        self.tabla.heading("Código", text="Código ▼")
        self.tabla.bind("<Double-1>", self._doble_clic)

        pie = ttk.Frame(self)
        pie.pack(fill=tk.X, pady=(10, 0))

        self.boton_anterior = ttk.Button(
            pie, text="‹ Anterior", command=self._periodo_anterior
        )
        self.boton_anterior.pack(side=tk.LEFT)
        ttk.Label(pie, text="Mes:").pack(side=tk.LEFT, padx=(12, 6))
        self.variable_periodo = tk.StringVar()
        self.selector_periodo = ttk.Combobox(
            pie, textvariable=self.variable_periodo, state="readonly", width=18
        )
        self.selector_periodo.pack(side=tk.LEFT)
        self.selector_periodo.bind("<<ComboboxSelected>>", self._elegir_periodo)
        self.boton_siguiente = ttk.Button(
            pie, text="Siguiente ›", command=self._periodo_siguiente
        )
        self.boton_siguiente.pack(side=tk.LEFT, padx=6)
        self.etiqueta_pagina = ttk.Label(pie, style="Subtitulo.TLabel")
        self.etiqueta_pagina.pack(side=tk.LEFT, padx=(6, 12))

        ttk.Button(
            pie, text="Ver detalle", style="Acento.TButton",
            command=self._ver_detalle,
        ).pack(side=tk.RIGHT)
        ttk.Button(
            pie, text="Eliminar membresía", style="Peligro.TButton",
            command=self._eliminar,
        ).pack(side=tk.RIGHT, padx=6)
        ttk.Button(
            pie, text="Editar fechas", command=self._editar_fechas
        ).pack(side=tk.RIGHT)

    # --- Paginación por mes y año -----------------------------------------

    def _periodo_actual(self):
        if not self._periodos or self._indice_periodo is None:
            return None
        return self._periodos[self._indice_periodo]

    def _reconstruir_periodos(self, con_busqueda):
        """Arma las páginas desde el mes más antiguo al más nuevo."""
        seleccionado = self._periodo_actual()
        actual = (hoy().year, hoy().month)
        meses = {_periodo(membresia) for membresia in self._resultados}

        if con_busqueda:
            if meses:
                self._periodos = list(_meses_entre(min(meses), max(meses)))
            else:
                self._periodos = [seleccionado or actual]
        else:
            meses.add(actual)
            self._periodos = list(_meses_entre(min(meses), max(meses)))

        if con_busqueda and meses and seleccionado not in meses:
            seleccionado = max(meses)
        if seleccionado in self._periodos:
            self._indice_periodo = self._periodos.index(seleccionado)
        elif actual in self._periodos:
            self._indice_periodo = self._periodos.index(actual)
        else:
            self._indice_periodo = 0

    def _refrescar_tabla(self):
        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)
        self._membresias.clear()

        periodo = self._periodo_actual()
        visibles = [
            membresia
            for membresia in self._resultados
            if _periodo(membresia) == periodo
        ]
        visibles.sort(key=_clave_orden, reverse=True)

        fecha = a_texto(hoy())
        vigentes = 0
        for membresia in visibles:
            if membresia.fecha_inicio <= fecha <= membresia.fecha_fin:
                estado = ESTADO_VIGENTE
                vigentes += 1
            elif fecha < membresia.fecha_inicio:
                estado = ESTADO_FUTURA
            else:
                estado = ESTADO_VENCIDO

            iid = str(membresia.id)
            self._membresias[iid] = membresia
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
            text=(
                f"{_etiqueta_periodo(periodo)}  •  "
                f"{_cantidad(len(visibles), 'membresía', 'membresías')}  •  "
                f"{_cantidad(vigentes, 'vigente', 'vigentes')} hoy"
            )
        )
        self._actualizar_controles()

    def _actualizar_controles(self):
        total = len(self._periodos)
        etiquetas = [_etiqueta_periodo(periodo) for periodo in self._periodos]
        self.selector_periodo.configure(values=etiquetas)
        self.variable_periodo.set(etiquetas[self._indice_periodo])
        self.etiqueta_pagina.configure(
            text=f"Página {self._indice_periodo + 1} de {total}"
        )
        indice = self._indice_periodo
        self.boton_anterior.configure(
            state=tk.NORMAL if indice > 0 else tk.DISABLED
        )
        self.boton_siguiente.configure(
            state=tk.NORMAL if indice < total - 1 else tk.DISABLED
        )

    def _periodo_anterior(self):
        if self._indice_periodo > 0:
            self._indice_periodo -= 1
            self._refrescar_tabla()

    def _periodo_siguiente(self):
        if self._indice_periodo < len(self._periodos) - 1:
            self._indice_periodo += 1
            self._refrescar_tabla()

    def _elegir_periodo(self, _evento=None):
        etiqueta = self.variable_periodo.get()
        for indice, periodo in enumerate(self._periodos):
            if _etiqueta_periodo(periodo) == etiqueta:
                self._indice_periodo = indice
                break
        self._refrescar_tabla()

    def refrescar(self):
        termino = self.variable.get().strip()
        fecha = a_texto(hoy())
        membresias = membership_repository.listar()
        if termino:
            resultados = []
            for membresia in membresias:
                if membresia.fecha_inicio <= fecha <= membresia.fecha_fin:
                    estado = ESTADO_VIGENTE
                elif fecha < membresia.fecha_inicio:
                    estado = ESTADO_FUTURA
                else:
                    estado = ESTADO_VENCIDO
                if _coincide_membresia(membresia, termino, estado):
                    resultados.append(membresia)
            self._resultados = resultados
        else:
            self._resultados = membresias
        self._reconstruir_periodos(bool(termino))
        self._refrescar_tabla()

    def _limpiar(self):
        self.variable.set("")

    # --- Acciones sobre la membresía seleccionada -------------------------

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
