"""Ventana principal y navegación entre pantallas."""

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from config.constants import NOMBRE_APLICACION, RUTA_ICONO, VERSION
from database.schema import inicializar
from repositories import member_repository
from services import backup_service, update_service
from ui import theme
from ui.views.calendar import CalendarioView
from ui.views.home import InicioView
from ui.views.member_detail import DetalleMiembroView
from ui.views.member_form import AltaMiembroView
from ui.views.membership_types import TiposMembresiaView
from ui.views.memberships import MembresiasView
from ui.views.update_dialog import DialogoActualizacion
from utils.dates import MESES, hoy

_ESPERA_ACTUALIZACION = 1200  # ms antes de consultar GitHub al abrir
_SONDEO_ACTUALIZACION = 200  # ms entre revisiones de la consulta en segundo plano


class App(tk.Tk):
    def __init__(self):
        inicializar()
        super().__init__()
        self.title(f"{NOMBRE_APLICACION} v{VERSION}")
        self.geometry("1160x740")
        self.minsize(1000, 640)
        if RUTA_ICONO.exists():
            try:
                self.iconbitmap(str(RUTA_ICONO))
            except tk.TclError:
                pass
        theme.aplicar(self)

        self._construir_menu()
        self._construir_barra()
        self.contenedor = ttk.Frame(self)
        self.contenedor.pack(fill=tk.BOTH, expand=True, padx=14, pady=(6, 14))
        self.vista_actual = None
        self._cola_actualizaciones = queue.Queue()
        self._sondeo_actualizacion = None
        self._actualizacion_manual = False
        self.mostrar("inicio")
        self.after(_ESPERA_ACTUALIZACION, self._comprobar_actualizaciones)

    def _construir_menu(self):
        barra_menu = tk.Menu(self)

        menu_datos = tk.Menu(barra_menu, tearoff=False)
        menu_datos.add_command(
            label="Exportar",
            command=self._exportar_base_datos,
        )
        menu_datos.add_command(
            label="Importar",
            command=self._importar_base_datos,
        )
        barra_menu.add_cascade(label="Datos", menu=menu_datos)

        menu_ayuda = tk.Menu(barra_menu, tearoff=False)
        menu_ayuda.add_command(
            label="Buscar actualizaciones...",
            command=self._buscar_actualizaciones_manual,
        )
        menu_ayuda.add_separator()
        menu_ayuda.add_command(label="Acerca de", command=self._mostrar_acerca_de)
        barra_menu.add_cascade(label="Ayuda", menu=menu_ayuda)
        self.config(menu=barra_menu)

    def _mostrar_acerca_de(self):
        messagebox.showinfo(
            NOMBRE_APLICACION,
            f"{NOMBRE_APLICACION}\n"
            f"Versión instalada: {VERSION}\n\n"
            "Gestión de membresías y asistencias.",
            parent=self,
        )

    # --- Datos (exportar / importar) --------------------------------------

    def _exportar_base_datos(self):
        destino = filedialog.asksaveasfilename(
            parent=self,
            title="Exportar base de datos",
            defaultextension=".db",
            initialfile="imperium_fitness.db",
            filetypes=[("Base de datos SQLite", "*.db"), ("Todos los archivos", "*.*")],
        )
        if not destino:
            return
        try:
            ruta = backup_service.exportar(Path(destino))
        except Exception as error:
            messagebox.showerror(
                NOMBRE_APLICACION,
                f"No se pudo exportar la base de datos.\n\n{error}",
                parent=self,
            )
            return
        messagebox.showinfo(
            NOMBRE_APLICACION,
            f"Base de datos exportada correctamente en:\n{ruta}",
            parent=self,
        )

    def _importar_base_datos(self):
        origen = filedialog.askopenfilename(
            parent=self,
            title="Importar base de datos",
            filetypes=[("Base de datos SQLite", "*.db"), ("Todos los archivos", "*.*")],
        )
        if not origen:
            return

        confirmado = messagebox.askyesno(
            "Importar base de datos",
            "Esto reemplazará los datos actuales por los del archivo "
            "seleccionado.\n\n"
            "Antes de importar se creará una copia de seguridad automática de "
            "tu base actual.\n\n"
            "¿Deseas continuar?",
            parent=self,
        )
        if not confirmado:
            return

        try:
            respaldo = backup_service.importar(Path(origen))
        except backup_service.ErrorImportacion as error:
            messagebox.showerror(
                NOMBRE_APLICACION,
                f"No se pudo importar la base de datos.\n\n{error}",
                parent=self,
            )
            return
        except Exception as error:
            messagebox.showerror(
                NOMBRE_APLICACION,
                f"No se pudo importar la base de datos.\n\n{error}",
                parent=self,
            )
            return

        self.mostrar("inicio")
        mensaje = "Base de datos importada correctamente."
        if respaldo:
            mensaje += f"\n\nCopia de seguridad creada en:\n{respaldo}"
        messagebox.showinfo(NOMBRE_APLICACION, mensaje, parent=self)

    def _construir_barra(self):
        barra = ttk.Frame(self, style="Panel.TFrame")
        barra.pack(fill=tk.X, side=tk.TOP)
        ttk.Label(barra, text="IMPERIUM  FITNESS", style="Titulo.TLabel").pack(
            side=tk.LEFT, padx=(18, 28), pady=10
        )

        destinos = (
            ("Inicio", "inicio"),
            ("Membresías", "membresias"),
            ("Nuevo miembro", "alta"),
            ("Tipos de membresía", "tipos"),
        )
        for texto, nombre in destinos:
            ttk.Button(
                barra,
                text=texto,
                command=lambda destino=nombre: self.mostrar(destino),
            ).pack(side=tk.LEFT, padx=3)

        fecha = hoy()
        ttk.Label(
            barra,
            text=f"{fecha.day:02d} {MESES[fecha.month - 1]} {fecha.year}",
            style="PanelSuave.TLabel",
        ).pack(side=tk.RIGHT, padx=18)
        ttk.Button(
            barra,
            text="Actualizar",
            command=self._buscar_actualizaciones_manual,
            width=10,
        ).pack(side=tk.RIGHT, padx=(0, 6), pady=8)

    def mostrar(self, nombre, **datos):
        if (
            nombre == "detalle"
            and member_repository.obtener(datos.get("id_miembro")) is None
        ):
            messagebox.showwarning(NOMBRE_APLICACION, "El miembro ya no existe.")
            nombre, datos = "inicio", {}

        clases = {
            "inicio": InicioView,
            "membresias": MembresiasView,
            "alta": AltaMiembroView,
            "detalle": DetalleMiembroView,
            "calendario": CalendarioView,
            "tipos": TiposMembresiaView,
        }
        if self.vista_actual is not None:
            self.vista_actual.destroy()
        self.vista_actual = clases[nombre](self, self.contenedor, **datos)
        self.vista_actual.pack(fill=tk.BOTH, expand=True)

    # --- Actualizaciones ---------------------------------------------------

    def _comprobar_actualizaciones(self):
        """Consulta el último release de GitHub sin bloquear la interfaz."""
        try:
            if not update_service.debe_comprobar():
                return
        except Exception:
            return
        self._iniciar_busqueda_actualizacion(manual=False)

    def _buscar_actualizaciones_manual(self):
        """Permite abrir la búsqueda aunque se haya postergado antes."""
        if self._sondeo_actualizacion is not None:
            return
        self._iniciar_busqueda_actualizacion(manual=True)

    def _iniciar_busqueda_actualizacion(self, manual):
        if self._sondeo_actualizacion is not None:
            return
        self._actualizacion_manual = manual
        if manual:
            self.config(cursor="watch")
            self.update_idletasks()
        hilo = threading.Thread(target=self._buscar_actualizacion, daemon=True)
        hilo.start()
        self._sondeo_actualizacion = self.after(
            _SONDEO_ACTUALIZACION, self._revisar_actualizacion
        )

    def _buscar_actualizacion(self):
        try:
            actualizacion = update_service.consultar_actualizacion()
            self._cola_actualizaciones.put(("ok", actualizacion))
        except Exception as error:
            self._cola_actualizaciones.put(("error", str(error)))

    def _revisar_actualizacion(self):
        self._sondeo_actualizacion = None
        try:
            tipo, actualizacion = self._cola_actualizaciones.get_nowait()
        except queue.Empty:
            self._sondeo_actualizacion = self.after(
                _SONDEO_ACTUALIZACION, self._revisar_actualizacion
            )
            return
        manual = self._actualizacion_manual
        self._actualizacion_manual = False
        if manual:
            self.config(cursor="")

        if tipo == "ok" and actualizacion is not None:
            DialogoActualizacion(self, actualizacion)
            return

        if manual:
            if tipo == "ok":
                messagebox.showinfo(
                    NOMBRE_APLICACION,
                    f"Ya tienes la última versión ({VERSION}).",
                    parent=self,
                )
            else:
                messagebox.showwarning(
                    NOMBRE_APLICACION,
                    "No se pudo comprobar si hay actualizaciones. "
                    "Verifica tu conexión e inténtalo de nuevo.",
                    parent=self,
                )
