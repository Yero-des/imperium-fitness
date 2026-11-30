"""Alta y edición de miembros."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import TIPO_PERSONAL, TIPOS_MIEMBRO
from models.member import Miembro
from repositories import member_repository
from services import validation


class AltaMiembroView(ttk.Frame):
    def __init__(self, app, padre, id_miembro=None):
        super().__init__(padre)
        self.app = app
        self.id_miembro = id_miembro
        self.original = member_repository.obtener(id_miembro) if id_miembro else None
        self.vars = {
            "nombre": tk.StringVar(),
            "apellido": tk.StringVar(),
            "celular": tk.StringVar(),
            "tipo": tk.StringVar(value=TIPO_PERSONAL),
        }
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
            text=("Nombres y apellidos en mayúsculas. Máximo 2 nombres "
                  "y 2 apellidos. El celular es opcional; si se ingresa, "
                  "debe tener 9 dígitos y empezar con 9."),
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, pady=(0, 14))

        formulario = ttk.LabelFrame(self, text=" Datos del miembro ")
        formulario.pack(fill=tk.X, padx=4, pady=4)

        campos = (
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
                    formulario, textvariable=self.vars[clave],
                    values=list(TIPOS_MIEMBRO), state="readonly", width=32,
                )
                control.current(TIPOS_MIEMBRO.index(TIPO_PERSONAL))
            else:
                control = ttk.Entry(formulario, textvariable=self.vars[clave], width=36)
            control.grid(row=fila, column=1, sticky=tk.W, pady=9)
        formulario.grid_columnconfigure(1, weight=1)
        formulario.pack(padx=4, pady=4, ipadx=12, ipady=12)

        botones = ttk.Frame(self)
        botones.pack(fill=tk.X, pady=(16, 0))
        ttk.Button(botones, text="Cancelar",
                   command=lambda: self.app.mostrar("inicio")).pack(side=tk.LEFT)
        ttk.Button(botones, text="Guardar", style="Acento.TButton",
                   command=self._guardar).pack(side=tk.RIGHT)

    def _cargar_original(self):
        for clave in ("nombre", "apellido", "celular", "tipo"):
            self.vars[clave].set(getattr(self.original, clave) or "")

    def _guardar(self):
        try:
            nombre = validation.normalizar_nombre(self.vars["nombre"].get(), "nombre")
            apellido = validation.normalizar_nombre(
                self.vars["apellido"].get(), "apellido"
            )
            celular = validation.normalizar_celular(self.vars["celular"].get())
            tipo = validation.validar_tipo(self.vars["tipo"].get())
        except ValueError as error:
            messagebox.showerror("Datos inválidos", str(error), parent=self)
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
        )
        if self.id_miembro:
            member_repository.actualizar(miembro)
            mensaje = "Datos del miembro actualizados."
        else:
            self.id_miembro = member_repository.crear(miembro)
            mensaje = "Miembro registrado correctamente."

        messagebox.showinfo("Imperium Fitness", mensaje, parent=self)
        self.app.mostrar("detalle", id_miembro=self.id_miembro)
