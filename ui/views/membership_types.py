"""Alta y modificación de los tipos de membresía."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import MONEDA
from models.membership import TipoMembresia
from repositories import membership_type_repository
from ui.widgets.table import crear_tabla
from services import validation


class TiposMembresiaView(ttk.Frame):
    def __init__(self, app, padre):
        super().__init__(padre)
        self.app = app
        self.id_tipo = None
        self.tipos = {}
        self.vars = {
            "nombre": tk.StringVar(),
            "duracion": tk.StringVar(),
            "precio": tk.StringVar(),
            "precio_estudiante": tk.StringVar(),
            "descripcion": tk.StringVar(),
            "activa": tk.BooleanVar(value=True),
        }
        self._construir()
        self.refrescar()

    def _construir(self):
        ttk.Label(self, text="Tipos de membresía",
                  style="Titulo.TLabel").pack(anchor=tk.W, pady=(0, 4))
        ttk.Label(
            self,
            text=(f"Precios en soles peruanos ({MONEDA}). Puede agregar tipos "
                  "nuevos o modificar los existentes."),
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, pady=(0, 4))
        ttk.Label(
            self,
            text="Arrastre una fila para cambiar el orden; se guarda automáticamente.",
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, pady=(0, 10))

        cuerpo = ttk.Frame(self)
        cuerpo.pack(fill=tk.BOTH, expand=True)

        izquierda = ttk.Frame(cuerpo, style="Panel.TFrame")
        izquierda.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        marco, self.tabla = crear_tabla(
            izquierda,
            ("Tipo", "Días", "Precio", "Precio est.", "Descripción", "Estado"),
            (170, 60, 90, 95, 190, 85),
            altura=12,
        )
        marco.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.tabla.bind("<<TreeviewSelect>>", self._al_seleccionar)
        self._fila_arrastrada = None
        self._arrastre_movido = False
        self.tabla.bind("<ButtonPress-1>", self._iniciar_arrastre)
        self.tabla.bind("<B1-Motion>", self._mover_arrastre)
        self.tabla.bind("<ButtonRelease-1>", self._terminar_arrastre)

        derecha = ttk.LabelFrame(cuerpo, text=" Datos del tipo ")
        derecha.pack(side=tk.RIGHT, fill=tk.Y, padx=4, pady=4)

        campos = (
            ("Nombre", "nombre"),
            ("Duración (días)", "duracion"),
            (f"Precio ({MONEDA})", "precio"),
            (f"Precio estudiante ({MONEDA})", "precio_estudiante"),
            ("Descripción", "descripcion"),
        )
        for fila, (etiqueta, clave) in enumerate(campos):
            ttk.Label(derecha, text=f"{etiqueta}:").grid(
                row=fila, column=0, sticky=tk.W, padx=(14, 8), pady=8
            )
            ttk.Entry(derecha, textvariable=self.vars[clave], width=26).grid(
                row=fila, column=1, sticky=tk.W, pady=8
            )
        ttk.Label(derecha, text="Activo:").grid(
            row=len(campos), column=0, sticky=tk.W, padx=(14, 8), pady=8
        )
        ttk.Checkbutton(derecha, variable=self.vars["activa"]).grid(
            row=len(campos), column=1, sticky=tk.W, pady=8
        )
        ttk.Label(
            derecha,
            text="Deje el precio de estudiante vacío para usar el precio normal.",
            style="Subtitulo.TLabel", wraplength=250, justify=tk.LEFT,
        ).grid(row=len(campos) + 1, column=0, columnspan=2, sticky=tk.W,
               padx=14, pady=(2, 10))

        botones = ttk.Frame(derecha)
        botones.grid(row=len(campos) + 2, column=0, columnspan=2, sticky=tk.EW,
                     padx=14, pady=(4, 14))
        ttk.Button(botones, text="Limpiar", command=self._limpiar).pack(
            side=tk.LEFT)
        ttk.Button(botones, text="Guardar", style="Acento.TButton",
                   command=self._guardar).pack(side=tk.RIGHT)
        derecha.pack(ipadx=10, ipady=10)

    def refrescar(self):
        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)
        tipos = membership_type_repository.listar()
        self.tipos = {tipo.id: tipo for tipo in tipos}
        for tipo in tipos:
            self.tabla.insert(
                "", tk.END, iid=str(tipo.id),
                values=(
                    tipo.nombre,
                    tipo.duracion_dias,
                    f"{MONEDA} {tipo.precio:.2f}",
                    (f"{MONEDA} {tipo.precio_estudiante:.2f}"
                     if tipo.precio_estudiante is not None else "-"),
                    tipo.descripcion,
                    "Activa" if tipo.activa else "Inactiva",
                ),
            )

    def _iniciar_arrastre(self, evento):
        self._fila_arrastrada = self.tabla.identify_row(evento.y)
        self._arrastre_movido = False
        if self._fila_arrastrada:
            self.tabla.selection_set(self._fila_arrastrada)
            self.tabla.configure(cursor="fleur")

    def _mover_arrastre(self, evento):
        origen = self._fila_arrastrada
        if not origen:
            return
        destino = self.tabla.identify_row(evento.y)
        if not destino or destino == origen:
            return
        indice = self.tabla.index(destino)
        valores = self.tabla.item(origen, "values")
        self.tabla.delete(origen)
        self.tabla.insert("", indice, iid=origen, values=valores)
        self.tabla.selection_set(origen)
        self._arrastre_movido = True
        return "break"

    def _terminar_arrastre(self, evento=None):
        if not self._fila_arrastrada:
            return
        fila = self._fila_arrastrada
        self._fila_arrastrada = None
        self.tabla.configure(cursor="")
        if not self._arrastre_movido:
            return
        self._arrastre_movido = False
        ids = [int(iid) for iid in self.tabla.get_children()]
        membership_type_repository.reordenar(ids)
        self.refrescar()
        self.tabla.selection_set(str(fila))

    def _al_seleccionar(self, evento=None):
        seleccion = self.tabla.selection()
        if not seleccion:
            return
        tipo = self.tipos.get(int(seleccion[0]))
        if tipo is None:
            return
        self.id_tipo = tipo.id
        self.vars["nombre"].set(tipo.nombre)
        self.vars["duracion"].set(str(tipo.duracion_dias))
        self.vars["precio"].set(f"{tipo.precio:.2f}")
        self.vars["precio_estudiante"].set(
            f"{tipo.precio_estudiante:.2f}"
            if tipo.precio_estudiante is not None else ""
        )
        self.vars["descripcion"].set(tipo.descripcion)
        self.vars["activa"].set(tipo.activa)

    def _limpiar(self):
        self.id_tipo = None
        for clave in (
            "nombre", "duracion", "precio", "precio_estudiante", "descripcion"
        ):
            self.vars[clave].set("")
        self.vars["activa"].set(True)
        for elemento in self.tabla.selection():
            self.tabla.selection_remove(elemento)

    def _guardar(self):
        try:
            nombre = validation.validar_texto(self.vars["nombre"].get(), "nombre")
            duracion = validation.validar_entero_positivo(
                self.vars["duracion"].get(), "duración"
            )
            precio = validation.validar_precio(self.vars["precio"].get(), "precio")
            precio_estudiante = validation.validar_precio(
                self.vars["precio_estudiante"].get(),
                "precio de estudiante",
                opcional=True,
            )
        except ValueError as error:
            messagebox.showerror("Datos inválidos", str(error), parent=self)
            return

        if membership_type_repository.existe_nombre(nombre, self.id_tipo):
            messagebox.showerror(
                "Tipo repetido", "Ya existe un tipo de membresía con ese nombre.",
                parent=self,
            )
            return

        tipo = TipoMembresia(
            nombre=nombre,
            duracion_dias=duracion,
            precio=precio,
            precio_estudiante=precio_estudiante,
            descripcion=self.vars["descripcion"].get().strip(),
            activa=self.vars["activa"].get(),
            id=self.id_tipo,
        )
        if self.id_tipo:
            membership_type_repository.actualizar(tipo)
            mensaje = "Tipo de membresía actualizado."
        else:
            membership_type_repository.crear(tipo)
            mensaje = "Tipo de membresía agregado."

        messagebox.showinfo("Imperium Fitness", mensaje, parent=self)
        self.refrescar()
        self._limpiar()
