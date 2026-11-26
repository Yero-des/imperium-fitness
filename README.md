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
  muestra el nombre completo en una columna y el inicio/fin de la última
  membresía en otra, y permite ordenar haciendo clic en cualquier encabezado.
  No aplica colores por estado (colorear solo una celda exigía otra tabla y
  rompía el acceso al detalle).
- Alta y edición de miembros (nombre, apellido, celular **opcional** y tipo
  `estudiante`/`personal`). Nombres y apellidos se guardan en mayúsculas,
  con máximo 2 nombres y 2 apellidos; si se ingresa celular debe tener 9 dígitos.
- Detalle del miembro con estado de su membresía, historial y **check-in**
  (solo se permite si `fecha_inicio <= hoy <= fecha_fin`). El botón “Marcar
  asistencia” usa el estilo dorado `Acento.TButton` y se habilita solo con
  membresía vigente y si el miembro aún no marcó asistencia hoy: se permite una
  sola asistencia por día. El de nueva membresía solo se habilita cuando no hay
  membresía vigente ni futura.
- Eliminación de un miembro y todos sus registros (membresías y asistencias) con
  confirmación desde el detalle.
- Registro de membresías con cálculo automático de la fecha de fin según el tipo.
  Solo se permite si el miembro no tiene membresía o si la anterior ya expiró.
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
config/                 constantes y ruta de la base de datos
database/               conexión, esquema, migraciones y datos iniciales
models/                 entidades de dominio
repositories/           consultas SQLite
services/               validaciones y reglas de negocio
utils/                  ayudas de fechas y formatos
ui/                     ventana principal, estilos, widgets y vistas
```

## Verificación mínima

```bash
python -m py_compile main.py
python main.py
```
