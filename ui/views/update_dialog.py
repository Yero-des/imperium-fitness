"""Diálogo que avisa de una nueva versión y descarga su instalador."""

import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import NOMBRE_APLICACION, VERSION
from services import update_service
from ui import theme


def _megabytes(cantidad: int) -> str:
    return f"{cantidad / (1024 * 1024):.1f} MB"


class DialogoActualizacion(tk.Toplevel):
    """Muestra las novedades del release y actualiza con el instalador."""

    def __init__(self, app, actualizacion):
        super().__init__(app)
        self.app = app
        self.actualizacion = actualizacion
        self._cola = queue.Queue()
        self._cancelar = threading.Event()
        self._descargando = False
        self._instalando = False
        self._sondeo = None
        self._temporizador = None

        self.title("Actualización disponible")
        self.transient(app)
        self.resizable(False, False)
        self.configure(bg=theme.FONDO)
        self._construir()
        self.protocol("WM_DELETE_WINDOW", self._cerrar)
        self.bind("<Destroy>", self._al_destruir)
        self.grab_set()

    # --- Construcción ------------------------------------------------------

    def _construir(self):
        ttk.Label(
            self, text="Actualización disponible", style="Titulo.TLabel"
        ).pack(anchor=tk.W, padx=18, pady=(16, 4))
        ttk.Label(
            self,
            text=(
                f"Tienes instalada la versión {VERSION} de "
                f"{NOMBRE_APLICACION} y la más reciente es la "
                f"{self.actualizacion.version}."
            ),
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, padx=18, pady=(0, 10))

        marco = ttk.LabelFrame(self, text=" Novedades de la versión ")
        marco.pack(fill=tk.BOTH, expand=True, padx=18, pady=4)

        contenedor = ttk.Frame(marco)
        contenedor.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        desplazamiento = ttk.Scrollbar(contenedor, orient=tk.VERTICAL)
        self.texto_notas = tk.Text(
            contenedor,
            width=72,
            height=10,
            wrap=tk.WORD,
            bg=theme.PANEL,
            fg=theme.TEXTO,
            insertbackground=theme.TEXTO,
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=theme.BORDE_CAMPO,
            highlightcolor=theme.BORDE_CAMPO,
            padx=8,
            pady=6,
            font=("Segoe UI", 10),
            yscrollcommand=desplazamiento.set,
        )
        desplazamiento.configure(command=self.texto_notas.yview)
        desplazamiento.pack(side=tk.RIGHT, fill=tk.Y)
        self.texto_notas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.texto_notas.insert(
            "1.0", self.actualizacion.notas or "Sin notas de la versión."
        )
        self.texto_notas.configure(state=tk.DISABLED)

        progreso = ttk.Frame(self)
        progreso.pack(fill=tk.X, padx=18, pady=(10, 0))
        self.barra = ttk.Progressbar(
            progreso,
            style="Acento.Horizontal.TProgressbar",
            mode="determinate",
            maximum=100,
            value=0,
        )
        self.barra.pack(fill=tk.X)
        self.etiqueta_estado = ttk.Label(progreso, style="Subtitulo.TLabel")
        self.etiqueta_estado.pack(anchor=tk.W, pady=(4, 0))

        if not update_service.esta_instalada():
            ttk.Label(
                self,
                text=(
                    "Ejecutas la aplicación desde el código fuente: la "
                    "actualización automática solo está disponible en la "
                    "versión instalada. Usa “Ver en GitHub” para descargarla."
                ),
                style="Subtitulo.TLabel",
                wraplength=560,
                justify=tk.LEFT,
            ).pack(anchor=tk.W, padx=18, pady=(8, 0))

        botones = ttk.Frame(self)
        botones.pack(fill=tk.X, padx=18, pady=(12, 16))
        ttk.Button(
            botones, text="Ver en GitHub", command=self._abrir_github
        ).pack(side=tk.LEFT)
        self.boton_cancelar = ttk.Button(
            botones, text="Preguntar más tarde", command=self._cerrar
        )
        self.boton_cancelar.pack(side=tk.LEFT, padx=6)

        self.boton_actualizar = None
        if update_service.esta_instalada():
            self.boton_actualizar = ttk.Button(
                botones,
                text="Actualizar ahora",
                style="Acento.TButton",
                command=self._actualizar,
            )
            self.boton_actualizar.pack(side=tk.RIGHT)

    # --- Descarga e instalación -------------------------------------------

    def _actualizar(self):
        if self._descargando or self._instalando or self.boton_actualizar is None:
            return
        self._descargando = True
        self._cancelar.clear()
        self.boton_actualizar.configure(state=tk.DISABLED)
        self.boton_cancelar.configure(text="Cancelar descarga", state=tk.NORMAL)
        self.etiqueta_estado.configure(text="Conectando con GitHub…")
        self.barra.configure(mode="indeterminate", value=0)
        self.barra.start(12)
        hilo = threading.Thread(
            target=self._descargar_en_hilo, daemon=True
        )
        hilo.start()
        self._sondeo = self.after(120, self._revisar_descarga)

    def _descargar_en_hilo(self):
        try:
            ruta = update_service.descargar_actualizacion(
                self.actualizacion,
                progreso=lambda hecho, total: self._cola.put(
                    ("progreso", hecho, total)
                ),
                cancelado=self._cancelar.is_set,
            )
        except update_service.DescargaCancelada:
            self._cola.put(("cancelada",))
        except update_service.ErrorActualizacion as error:
            self._cola.put(("error", str(error)))
        except Exception:  # una falla inesperada no debe romper la ventana
            self._cola.put(("error", "No se pudo descargar la actualización."))
        else:
            self._cola.put(("lista", ruta))

    def _revisar_descarga(self):
        self._sondeo = None
        while True:
            try:
                evento = self._cola.get_nowait()
            except queue.Empty:
                break
            self._procesar(evento)
            if not self._descargando:
                break
        if self._descargando:
            self._sondeo = self.after(120, self._revisar_descarga)

    def _procesar(self, evento):
        tipo = evento[0]
        if tipo == "progreso":
            self._mostrar_progreso(evento[1], evento[2])
        elif tipo == "cancelada":
            self._terminar_descarga()
            update_service.omitir_hasta_manana()
            self.etiqueta_estado.configure(text="Descarga cancelada.")
        elif tipo == "error":
            self._terminar_descarga()
            self.etiqueta_estado.configure(text="")
            messagebox.showerror(
                "Actualización", evento[1], parent=self
            )
        elif tipo == "lista":
            self._descargando = False
            self._instalando = True
            self.barra.stop()
            self.barra.configure(mode="determinate", maximum=100, value=100)
            self.boton_cancelar.configure(state=tk.DISABLED)
            self.etiqueta_estado.configure(
                text="Descarga completada. Iniciando el instalador…"
            )
            self._temporizador = self.after(
                500, lambda: self._instalar(evento[1])
            )

    def _mostrar_progreso(self, descargado, total):
        if total > 0:
            if str(self.barra.cget("mode")) != "determinate":
                self.barra.stop()
            porcentaje = min(100, round(descargado * 100 / total))
            self.barra.configure(
                mode="determinate", maximum=100, value=porcentaje
            )
            mensaje = (
                f"Descargando… {_megabytes(descargado)} de "
                f"{_megabytes(total)}"
            )
        else:
            mensaje = f"Descargando… {_megabytes(descargado)}"
        self.etiqueta_estado.configure(text=mensaje)

    def _terminar_descarga(self):
        self._descargando = False
        self.barra.stop()
        self.barra.configure(mode="determinate", maximum=100, value=0)
        self.boton_cancelar.configure(text="Preguntar más tarde", state=tk.NORMAL)
        if self.boton_actualizar is not None:
            self.boton_actualizar.configure(state=tk.NORMAL)

    def _instalar(self, ruta):
        try:
            update_service.lanzar_instalador(ruta)
        except update_service.ErrorActualizacion as error:
            self._instalando = False
            self._terminar_descarga()
            self.etiqueta_estado.configure(text="")
            messagebox.showerror("Actualización", str(error), parent=self)
            return
        self.destroy()
        self.app.destroy()

    # --- Acciones generales -----------------------------------------------

    def _abrir_github(self):
        update_service.abrir_pagina_actualizaciones(self.actualizacion.pagina)

    def _cerrar(self):
        if self._instalando:
            return
        if self._descargando:
            self._cancelar.set()
            self.boton_cancelar.configure(state=tk.DISABLED)
            self.etiqueta_estado.configure(text="Cancelando descarga…")
            return
        update_service.omitir_hasta_manana()
        self.destroy()

    def _al_destruir(self, evento):
        if evento.widget is not self:
            return
        for identificador in (self._sondeo, self._temporizador):
            if identificador is not None:
                try:
                    self.after_cancel(identificador)
                except tk.TclError:
                    pass
        self._sondeo = None
        self._temporizador = None
