"""Alta y edición de miembros."""

import queue
import re
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import TIPO_PERSONAL, TIPOS_MIEMBRO
from models.member import Miembro
from repositories import member_repository
from services import dni_service, validation
from ui import theme

_RE_DNI_PARCIAL = re.compile(r"^[0-9]{0,8}$")
_ESPERA_DNI = 400  # milisegundos sin escribir antes de consultar el DNI


class AltaMiembroView(ttk.Frame):
    def __init__(self, app, padre, id_miembro=None):
        super().__init__(padre)
        self.app = app
        self.id_miembro = id_miembro
        self.original = member_repository.obtener(id_miembro) if id_miembro else None
        self.vars = {
            "dni": tk.StringVar(),
            "nombre": tk.StringVar(),
            "apellido": tk.StringVar(),
            "celular": tk.StringVar(),
            "tipo": tk.StringVar(value=TIPO_PERSONAL),
        }
        self._resultados_dni = queue.Queue()
        self._consultas_dni = 0
        self._sondeo_dni = None
        self._espera_dni = None
        self._ultimo_dni = ""
        self._construir()
        if self.original is not None:
            self._cargar_original()

    def _construir(self):
        titulo = "Editar miembro" if self.original else "Nuevo miembro"
        ttk.Label(self, text=titulo, style="Titulo.TLabel").pack(
            anchor=tk.W, pady=(0, 4)
        )
        ttk.Label(
            self,
            text=(
                "Escribe el DNI para completar el nombre y el apellido. "
                "Nombres y apellidos en mayúsculas. El celular es "
                "opcional; si se ingresa, debe tener 9 dígitos y "
                "empezar con 9."
            ),
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, pady=(0, 6))

        self.estado_dni = ttk.Label(self, text="", style="Subtitulo.TLabel")
        self.estado_dni.pack(anchor=tk.W, pady=(0, 10))

        formulario = ttk.LabelFrame(self, text=" Datos del miembro ")
        formulario.pack(fill=tk.X, padx=4, pady=4)

        campos = (
            ("DNI (opcional)", "dni"),
            ("Nombre", "nombre"),
            ("Apellido", "apellido"),
            ("Celular (opcional)", "celular"),
            ("Tipo", "tipo"),
        )
        for fila, (etiqueta, clave) in enumerate(campos):
            ttk.Label(formulario, text=f"{etiqueta}:").grid(
                row=fila, column=0, sticky=tk.W, padx=(16, 10), pady=9
            )
            if clave == "tipo":
                control = ttk.Combobox(
                    formulario,
                    textvariable=self.vars[clave],
                    values=list(TIPOS_MIEMBRO),
                    state="readonly",
                    width=32,
                )
                control.current(TIPOS_MIEMBRO.index(TIPO_PERSONAL))
            elif clave == "dni":
                control = ttk.Entry(
                    formulario,
                    textvariable=self.vars[clave],
                    width=36,
                    validate="key",
                    validatecommand=(self.register(self._validar_dni), "%P"),
                )
                self.entrada_dni = control
            else:
                control = ttk.Entry(formulario, textvariable=self.vars[clave], width=36)
            control.grid(row=fila, column=1, sticky=tk.W, pady=9)

        fila_anotaciones = len(campos)
        ttk.Label(formulario, text="Anotaciones (opcional):").grid(
            row=fila_anotaciones, column=0, sticky=tk.NW, padx=(16, 10), pady=9
        )
        self.texto_anotaciones = tk.Text(
            formulario,
            width=36,
            height=3,
            wrap=tk.WORD,
            bg=theme.PANEL,
            fg=theme.TEXTO,
            insertbackground=theme.TEXTO,
            relief=tk.FLAT,
            borderwidth=0,
            highlightthickness=1,
            highlightbackground=theme.BORDE_CAMPO,
            highlightcolor=theme.BORDE_CAMPO,
            padx=5,
            pady=4,
            font=("Segoe UI", 10),
        )
        self.texto_anotaciones.grid(row=fila_anotaciones, column=1, sticky=tk.W, pady=9)

        formulario.grid_columnconfigure(1, weight=1)
        formulario.pack(padx=4, pady=4, ipadx=12, ipady=12)

        self.vars["dni"].trace_add("write", self._al_escribir_dni)
        self.entrada_dni.bind("<FocusOut>", self._al_salir_dni)
        self.bind("<Destroy>", self._al_destruir)

        botones = ttk.Frame(self)
        botones.pack(fill=tk.X, pady=(16, 0))
        ttk.Button(
            botones, text="Cancelar", command=lambda: self.app.mostrar("inicio")
        ).pack(side=tk.LEFT)
        ttk.Button(
            botones, text="Guardar", style="Acento.TButton", command=self._guardar
        ).pack(side=tk.RIGHT)

    def _cargar_original(self):
        for clave in ("nombre", "apellido", "celular", "tipo"):
            self.vars[clave].set(getattr(self.original, clave) or "")
        self.texto_anotaciones.insert("1.0", self.original.anotaciones or "")

    # --- Consulta de DNI ---------------------------------------------------

    def _validar_dni(self, propuesto: str) -> bool:
        """El campo DNI solo acepta hasta 8 dígitos."""
        return bool(_RE_DNI_PARCIAL.fullmatch(propuesto))

    def _sigue_visible(self) -> bool:
        try:
            return bool(self.winfo_exists())
        except tk.TclError:
            return False

    def _cancelar_espera_dni(self):
        if self._espera_dni is not None:
            try:
                self.after_cancel(self._espera_dni)
            except tk.TclError:
                pass
            self._espera_dni = None

    def _al_escribir_dni(self, *_):
        self._cancelar_espera_dni()
        dni = self.vars["dni"].get().strip()
        if len(dni) != 8:
            self._ultimo_dni = ""
            self._mostrar_estado_dni("")
            return
        self._espera_dni = self.after(_ESPERA_DNI, self._consultar_dni)

    def _al_salir_dni(self, _evento=None):
        self._cancelar_espera_dni()
        if len(self.vars["dni"].get().strip()) == 8:
            self._consultar_dni()

    def _consultar_dni(self):
        """Lanza la consulta en segundo plano para no congelar la ventana."""
        self._espera_dni = None
        dni = self.vars["dni"].get().strip()
        if len(dni) != 8 or dni == self._ultimo_dni:
            return
        self._ultimo_dni = dni
        self._consultas_dni += 1
        self._mostrar_estado_dni("Consultando DNI…")
        hilo = threading.Thread(
            target=self._consultar_dni_en_hilo, args=(dni,), daemon=True
        )
        hilo.start()
        self._programar_sondeo_dni()

    def _consultar_dni_en_hilo(self, dni: str):
        try:
            nombre, apellido = dni_service.consultar_dni(dni)
        except dni_service.ErrorConsultaDni as error:
            self._resultados_dni.put((dni, "", "", str(error)))
        except Exception:  # cualquier falla inesperada no debe romper la vista
            self._resultados_dni.put((dni, "", "", "No se pudo consultar el DNI."))
        else:
            self._resultados_dni.put((dni, nombre, apellido, ""))

    def _programar_sondeo_dni(self):
        if self._sondeo_dni is None:
            self._sondeo_dni = self.after(120, self._revisar_resultados_dni)

    def _revisar_resultados_dni(self):
        self._sondeo_dni = None
        if not self._sigue_visible():
            return
        try:
            dni, nombre, apellido, error = self._resultados_dni.get_nowait()
        except queue.Empty:
            self._programar_sondeo_dni()
            return

        self._consultas_dni = max(0, self._consultas_dni - 1)
        if dni == self.vars["dni"].get().strip():
            if error:
                self._mostrar_estado_dni(error)
            else:
                self.vars["nombre"].set(nombre)
                self.vars["apellido"].set(apellido)
                self._mostrar_estado_dni("Nombre y apellido completados desde el DNI.")
        if self._consultas_dni > 0:
            self._programar_sondeo_dni()

    def _mostrar_estado_dni(self, texto: str):
        if self._sigue_visible():
            self.estado_dni.configure(text=texto)

    def _al_destruir(self, evento):
        if evento.widget is not self:
            return
        self._cancelar_espera_dni()
        if self._sondeo_dni is not None:
            try:
                self.after_cancel(self._sondeo_dni)
            except tk.TclError:
                pass
            self._sondeo_dni = None

    # --- Guardado ----------------------------------------------------------

    def _guardar(self):
        try:
            nombre = validation.normalizar_nombre(self.vars["nombre"].get(), "nombre")
            apellido = validation.normalizar_nombre(
                self.vars["apellido"].get(), "apellido"
            )
            celular = validation.normalizar_celular(self.vars["celular"].get())
            tipo = validation.validar_tipo(self.vars["tipo"].get())
            anotaciones = validation.normalizar_anotaciones(
                self.texto_anotaciones.get("1.0", "end-1c")
            )
        except ValueError as error:
            messagebox.showerror("Datos inválidos", str(error), parent=self)
            return

        dni = self.vars["dni"].get().strip()
        if dni and len(dni) != 8:
            messagebox.showerror(
                "Datos inválidos", "El DNI debe tener 8 dígitos.", parent=self
            )
            return

        if member_repository.existe_celular(celular, self.id_miembro):
            messagebox.showerror(
                "Celular repetido",
                "Ya existe otro miembro con ese número de celular.",
                parent=self,
            )
            return

        miembro = Miembro(
            nombre=nombre,
            apellido=apellido,
            celular=celular,
            tipo=tipo,
            id=self.id_miembro,
            fecha_registro=self.original.fecha_registro if self.original else "",
            anotaciones=anotaciones,
        )
        if self.id_miembro:
            member_repository.actualizar(miembro)
            mensaje = "Datos del miembro actualizados."
        else:
            self.id_miembro = member_repository.crear(miembro)
            mensaje = "Miembro registrado correctamente."

        messagebox.showinfo("Imperium Fitness", mensaje, parent=self)
        self.app.mostrar("detalle", id_miembro=self.id_miembro)
