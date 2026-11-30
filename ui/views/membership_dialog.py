"""Diálogo para registrar una membresía a un miembro."""

import tkinter as tk
from tkinter import messagebox, ttk

from config.constants import MONEDA
from ui import theme
from repositories import membership_type_repository
from services import membership_service
from ui.widgets.date_picker import abrir_calendario, cargar_icono_calendario
from utils.dates import (
    a_texto,
    desde_texto,
    formatear_fecha,
    hoy,
    sumar_dias_inclusivo,
)


class DialogoMembresia(tk.Toplevel):
    def __init__(self, master, miembro, al_guardar=None):
        super().__init__(master)
        self.miembro = miembro
        self.al_guardar = al_guardar or (lambda: None)
        self.title("Nueva membresía")
        self.resizable(False, False)
        self.transient(master)
        self.configure(bg=theme.FONDO)

        self.tipos = membership_type_repository.listar(solo_activas=True)
        self.variable_fecha = tk.StringVar(value=a_texto(hoy()))

        if not self.tipos:
            messagebox.showwarning(
                "Sin tipos de membresía",
                "Primero registre al menos un tipo de membresía activo.",
                parent=self,
            )
            self.after(0, self.destroy)
            return

        self._construir()
        self._actualizar_resumen()
        self.grab_set()

    def _construir(self):
        ttk.Label(
            self, text=f"Miembro: {self.miembro.nombre_completo}",
            style="Titulo.TLabel",
        ).pack(anchor=tk.W, padx=18, pady=(16, 6))
        ttk.Label(
            self, text=f"Tipo de miembro: {self.miembro.tipo.capitalize()}",
            style="Subtitulo.TLabel",
        ).pack(anchor=tk.W, padx=18, pady=(0, 14))

        marco = ttk.LabelFrame(self, text=" Datos de la membresía ")
        marco.pack(fill=tk.X, padx=18, pady=4)

        ttk.Label(marco, text="Tipo:").grid(row=0, column=0, sticky=tk.W,
                                            padx=(14, 8), pady=10)
        self.combo = ttk.Combobox(marco, width=42, state="readonly")
        self.combo["values"] = [
            self._etiqueta(tipo) for tipo in self.tipos
        ]
        self.combo.current(0)
        self.combo.grid(row=0, column=1, sticky=tk.W, pady=10)
        self.combo.bind("<<ComboboxSelected>>",
                        lambda evento: self._actualizar_resumen())

        ttk.Label(marco, text="Fecha de inicio:").grid(
            row=1, column=0, sticky=tk.W, padx=(14, 8), pady=10
        )
        fecha_frame = ttk.Frame(marco)
        fecha_frame.grid(row=1, column=1, sticky=tk.W, pady=10)
        estilo = ttk.Style(self)
        borde_blanco = "#FFFFFF"
        estilo.configure(
            "Fecha.TEntry",
            fieldbackground=theme.PANEL,
            foreground=theme.TEXTO,
            bordercolor=borde_blanco,
            borderwidth=1,
            relief="solid",
            padding=6,
        )
        estilo.configure(
            "IconoCalendario.TButton",
            background=theme.PANEL,
            foreground=theme.TEXTO,
            bordercolor=borde_blanco,
            borderwidth=1,
            relief="solid",
            padding=(8, 0),
        )
        estilo.map(
            "IconoCalendario.TButton",
            background=[("active", theme.PANEL_CLARO),
                        ("disabled", theme.PANEL)],
        )
        entrada_fecha = ttk.Entry(
            fecha_frame, textvariable=self.variable_fecha, width=20,
            style="Fecha.TEntry",
        )
        entrada_fecha.pack(side=tk.LEFT, padx=0, pady=0)
        entrada_fecha.bind("<KeyRelease>",
                           lambda evento: self._actualizar_resumen())

        self.icono_calendario = cargar_icono_calendario()
        boton_calendario = ttk.Button(
            fecha_frame, image=self.icono_calendario,
            style="IconoCalendario.TButton",
            command=lambda: abrir_calendario(
                self, self.variable_fecha, self._actualizar_resumen
            ),
        )
        boton_calendario.pack(side=tk.LEFT, padx=0, pady=0)

        # Iguala la altura del botón a la del campo para que los bordes
        # blancos queden alineados sin separación entre ambos controles.
        superior = inferior = 0
        for _ in range(4):
            estilo.configure(
                "IconoCalendario.TButton", padding=(8, superior, 8, inferior)
            )
            entrada_fecha.update_idletasks()
            boton_calendario.update_idletasks()
            diferencia = (
                entrada_fecha.winfo_reqheight()
                - boton_calendario.winfo_reqheight()
            )
            if diferencia == 0:
                break
            if diferencia > 0:
                inferior += diferencia
            else:
                restante = -diferencia
                quitar = min(restante, inferior)
                inferior -= quitar
                restante -= quitar
                superior -= min(restante, superior)
        ttk.Label(marco, text="Formato: AAAA-MM-DD", style="Subtitulo.TLabel").grid(
            row=2, column=1, sticky=tk.W, pady=(0, 10)
        )

        resumen = ttk.Frame(marco, style="Panel.TFrame")
        resumen.grid(row=3, column=0, columnspan=2, sticky=tk.W,
                     padx=14, pady=(4, 12))
        ttk.Label(resumen, text="Fecha de fin calculada:",
                  style="PanelSuave.TLabel").pack(side=tk.LEFT)
        self.etiqueta_fin = ttk.Label(resumen, style="Panel.TLabel",
                                      font=("Segoe UI", 10, "bold"))
        self.etiqueta_fin.pack(side=tk.LEFT, padx=(6, 24))
        ttk.Label(resumen, text="Precio:", style="PanelSuave.TLabel").pack(
            side=tk.LEFT)
        self.etiqueta_precio = ttk.Label(
            resumen, style="PanelTitulo.TLabel", font=("Segoe UI", 11, "bold")
        )
        self.etiqueta_precio.pack(side=tk.LEFT, padx=6)

        botones = ttk.Frame(self)
        botones.pack(fill=tk.X, padx=18, pady=(12, 16))
        ttk.Button(botones, text="Cancelar",
                   command=self.destroy).pack(side=tk.LEFT)
        ttk.Button(botones, text="Guardar membresía", style="Acento.TButton",
                   command=self._guardar).pack(side=tk.RIGHT)

    def _etiqueta(self, tipo):
        texto = f"{tipo.nombre}  ·  {tipo.duracion_dias} días  ·  {MONEDA} {tipo.precio:.2f}"
        if tipo.precio_estudiante is not None:
            texto += f"  (estudiantes {MONEDA} {tipo.precio_estudiante:.2f})"
        return texto

    def _tipo_actual(self):
        indice = self.combo.current()
        return self.tipos[indice] if 0 <= indice < len(self.tipos) else None

    def _actualizar_resumen(self):
        tipo = self._tipo_actual()
        if tipo is None:
            return
        try:
            inicio = desde_texto(self.variable_fecha.get())
        except ValueError:
            inicio = None
        fin = sumar_dias_inclusivo(inicio, tipo.duracion_dias) if inicio else None
        self.etiqueta_fin.configure(
            text=formatear_fecha(a_texto(fin)) if fin else "-"
        )
        self.etiqueta_precio.configure(
            text=f"{MONEDA} {tipo.precio_para(self.miembro.tipo):.2f}"
        )

    def _guardar(self):
        tipo = self._tipo_actual()
        if tipo is None:
            messagebox.showerror(
                "Datos inválidos", "Seleccione un tipo de membresía.", parent=self
            )
            return
        try:
            desde_texto(self.variable_fecha.get())
        except ValueError:
            messagebox.showerror(
                "Fecha inválida",
                "Ingrese una fecha válida con formato AAAA-MM-DD.",
                parent=self,
            )
            return

        try:
            membership_service.crear_desde_tipo(
                self.miembro.id, tipo.id, self.variable_fecha.get()
            )
        except (ValueError, RuntimeError) as error:
            messagebox.showerror("No se pudo guardar", str(error), parent=self)
            return

        messagebox.showinfo(
            "Membresía registrada",
            f"Se registró la membresía '{tipo.nombre}' para "
            f"{self.miembro.nombre_completo}.",
            parent=self,
        )
        self.al_guardar()
        self.destroy()
