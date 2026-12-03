# Imperium Fitness

Aplicación de escritorio para validar membresías y registrar asistencias de un gimnasio.
Usa **Python + Tkinter** y **SQLite** sin dependencias externas.

## Ejecutar

```bash
python main.py
```

Al iniciar se crea automáticamente `imperium_fitness.db` en la raíz con las tablas
`miembros`, `tipos_membresia`, `membresias` y `asistencias`, y se cargan los tipos
de membresía por defecto:

| Tipo | Duración | Precio | Precio estudiante |
|---|---:|---:|---:|
| 1/2 mes | 15 días | S/ 30.00 | — |
| 1 mes | 30 días | S/ 60.00 | S/ 40.00 |
| 3 meses | 90 días | S/ 150.00 | — |
| 6 meses + 1 mes gratis | 210 días | S/ 250.00 | — |

## Funcionalidades

- Búsqueda de miembros por **nombre y apellido completo** (p. ej. “JUAN PEREZ”)
  o por celular desde la pantalla principal, sin autocompletado. Una sola tabla
  muestra el nombre completo, el inicio/fin de la última membresía y un **✓**
  cuando el miembro ya marcó asistencia hoy (celda vacía si no). Permite ordenar haciendo clic en
  cualquier encabezado y recuerda ese orden al reiniciar. No aplica colores por
  estado (colorear solo una celda exigía otra tabla y rompía el acceso al detalle).
- Alta y edición de miembros (nombre, apellido, celular **opcional**, tipo
  `estudiante`/`personal` y **anotaciones opcionales**; **personal** es el valor
  por defecto al dar de alta). Nombres y apellidos se guardan en mayúsculas y sin
  límite de palabras; si se ingresa celular debe tener 9 dígitos. El campo **DNI**
  (opcional) completa el nombre y el apellido al escribir los 8 dígitos.
- Detalle del miembro con estado de su membresía, historial y **check-in**
  (solo se permite si `fecha_inicio <= hoy <= fecha_fin`). El botón “Marcar
  asistencia” usa el estilo dorado `Acento.TButton` y se habilita solo con
  membresía vigente y si el miembro aún no marcó asistencia hoy: se permite una
  sola asistencia por día; al marcarla se abre la pestaña “Asistencias”. El de
  nueva membresía se habilita cuando no hay membresía futura: se puede registrar
  otra aunque la actual siga vigente. Si el miembro tiene anotaciones, se muestran
  debajo de sus datos.
- Eliminación de un miembro y todos sus registros (membresías y asistencias) con
  confirmación desde el detalle.
- Panel **Membresías** (en la navegación, junto a “Inicio”) con todas las
  membresías registradas: **código** único (por ejemplo `NOV26-1`), miembro
  (nombre y apellido juntos), tipo, inicio, fin, precio pagado y estado
  (`VIGENTE`, `FUTURA` o `VENCIDO`). Incluye búsqueda por miembro, tipo o código,
  **paginación por mes y año** desde el mes más antiguo con membresías hasta el
  más nuevo (abre siempre en el mes actual) y la tabla siempre ordenada por
  código de forma descendente. Doble clic o “Ver detalle” abre el detalle del
  miembro; también permite eliminar la membresía con confirmación y editar solo
  sus fechas de inicio y fin.
- Registro de membresías con cálculo automático de la fecha de fin según el tipo.
  Cada membresía recibe un **código único** con el mes (3 letras), el año y una
  secuencia por mes/año (`NOV26-1`, `NOV26-2`, `DIC26-1`…), generado a partir de
  su fecha de inicio. El campo “Fecha de inicio” tiene un botón **Calendario**
  pegado al entry, con el
  icono del SVG `static/calendar.svg` y un borde blanco alineado con el del campo.
  Tkinter 8.6 no lee SVG, por eso se usa `static/calendar.png`, rasterización de ese
  SVG (no un icono dibujado). Se puede registrar otra membresía aunque la actual
  esté vigente; si existe una vigente, el diálogo propone como inicio el día
  siguiente a su fecha de fin y no acepta fechas anteriores a esa fecha. Si el
  miembro no tiene membresía vigente, se permiten fechas antiguas para registrar
  membresías históricas. Solo se bloquea si el miembro ya tiene una membresía
  futura (aún no iniciada).
- Alta y modificación de tipos de membresía. Puede arrastrar las filas de la tabla
  para cambiar su orden; se guarda en la base de datos y el combobox “Tipo:” del
  alta de membresía muestra los tipos en ese mismo orden. Los combobox usan un
  fondo, borde y flecha con contraste alto.
- Calendario mensual que resalta días con membresías vigentes o asistencias y
  permite consultar el detalle de cualquier fecha. No aparece en la navegación
  principal ni en el detalle del miembro (la opción del detalle se eliminó).

## Estructura

```
main.py                 entrada de la aplicación
build.py                compilación con PyInstaller; genera version.txt e installer.iss
version.txt             recursos de versión del ejecutable (se genera)
installer.iss           script de Inno Setup (se genera)
static/image.ico        icono de la ventana y del ejecutable
static/calendar.svg     icono original del botón Calendario (SVG del usuario)
static/calendar.png     rasterización del SVG para Tkinter 8.6
config/                 constantes, versión y rutas
database/               conexión, esquema, migraciones y datos iniciales
models/                 entidades de dominio
repositories/           consultas SQLite y preferencias persistentes
services/               validaciones y reglas de negocio
utils/                  ayudas de fechas y formatos
ui/widgets/date_picker.py  selector de fechas sin librerías externas
ui/widgets/date_field.py   entry de fecha + botón de calendario reutilizable
ui/                     ventana principal, estilos, widgets y vistas
```

## Compilación e instalador

Requiere PyInstaller (`python -m pip install pyinstaller`). Para generar todo:

```bash
python build.py
```

El script toma la versión de `config.constants.VERSION`, genera `version.txt`
(con los recursos de versión de Windows), compila con `--version-file` y deja
la carpeta en `dist/Imperium Fitness/`. También crea `installer.iss` con esa
ruta como `Source`, listo para abrir en Inno Setup. El icono del ejecutable y
de la ventana es `static/image.ico`. En la versión instalada la base de datos
se crea en `%APPDATA%\Imperium Fitness\imperium_fitness.db`.

## Verificación mínima

```bash
python -m py_compile main.py
python main.py
```
