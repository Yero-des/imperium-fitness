# AGENTS.md

## Estado del repositorio
- Repo inicializado: ya existe la estructura base; aún no hay suite de pruebas ni lint.
- Proyecto: **Imperium Fitness**, app de escritorio para validar membresías de gimnasio. La carpeta del repo es `imperium-fitnes` (sin la "s" en *fitness*); no la renombres.

## Comportamiento
- Para cada peticion larga asegurate de darme un texto descriptivo de los cambios mas importantes para poder copiarlo en mi commit
- No crees archivos temporales para hacer pruebas complejas en el diseño solo cambia el codigo directamente
- No toques los release-notes de docs a menos que se te pida explicitamente crear un nuevo release-notes de la version con el mismo formato
- Cuando te pida que crees un release notes para una version especifica usa gh release edit v.*.* --notes-file docs/release-notes-1.*.*.md

## Stack y convenciones
- Las carpetas y nombres de archivos deben ser en inglés. Los alias de módulos en el código también van en inglés (`theme`, `member_repository`, `membership_service`, etc.), aunque las entidades y mensajes sigan en español.
- Python con **Tkinter** (UI) y **sqlite3** (persistencia). Solo con bibliotecas de apoyo salvo petición explícita: no agregues ORM ni frameworks.
- Interfaz, mensajes y nombres de dominio en **español** (`miembro`, `membresia`, `asistencia`).
- Uso de soles peruanos como moneda principal.
- Los cambios de esquema de la BD se aplican como migración en `database/schema.py`, sin borrar `imperium_fitness.db`.
- Entrada prevista: `main.py` en la raíz (`python main.py`). BD SQLite en un único archivo en la raíz (`imperium_fitness.db`), creada automáticamente al iniciar.
- Dividir el proyecto en varias subcarpetas y no tener todo en main.py
- Cuando te pida una funcionalidad que no pueda ser resuelta de una forma convencional ejm (Colocar un color a una sola columna en una tabla) en lugar de crear una nueva tabla paralela (no convencional) como en el ejemplo consultame ok.
- Los estilos `TCombobox` deben tener contraste alto (fondo, borde y flecha visibles); no dejarlos en gris oscuro apenas legible.
- El orden de los tipos de membresía se edita arrastrando filas en su tabla (`ui/views/membership_types.py`) y se persiste en `tipos_membresia.orden` mediante `membership_type_repository.reordenar()`.
- La versión se define una sola vez en `config.constants.VERSION` y se muestra en el título de la ventana. El icono es `static/image.ico`, expuesto como `RUTA_ICONO` y empaquetado por `build.py`.
- `build.py` genera `version.txt` con los recursos de versión de Windows y llama a PyInstaller con `--version-file`. Compila en modo `onedir` en `dist/Imperium Fitness/` y escribe `installer.iss` apuntando a esa carpeta como `Source`, con un `AppId` fijo que actualiza la instalación existente y salida en `dist/installer/ImperiumFitness-Setup-<versión>.exe`. En el ejecutable, la BD se crea en `%APPDATA%/Imperium Fitness/` (Program Files no es escribible).
- Las actualizaciones se consultan con la API pública de GitHub (`releases/latest`) usando solo `urllib`, y se descarga el primer asset `.exe` del release verificando tamaño y el SHA-256 que publica GitHub. GitHub Actions (`.github/workflows/release.yml`) compila y publica el instalador al subir un tag `vX.Y.Z`; ese tag debe coincidir con `config.constants.VERSION` (el workflow falla si no coincide).
- El orden de ordenación elegido en la tabla principal se persiste en la tabla `preferencias` de la BD mediante `preference_repository`. El orden de los tipos de membresía se persiste en `tipos_membresia.orden`. La preferencia `actualizaciones_omitir_hasta` guarda hasta qué fecha no se vuelve a avisar de una actualización cuando el usuario cancela.
- La tabla del panel `Membresías` no persiste orden: siempre se ordena por `codigo` de forma descendente (año, mes y secuencia). Sus páginas son los meses/años de `fecha_inicio`, desde el más antiguo con membresías hasta el más nuevo, y siempre se incluye el mes actual como página inicial. La migración `_limpiar_orden_membresias_guardado()` borra la antigua preferencia `orden_tabla_membresias`.
- Al abrir, la app consulta en segundo plano el último release de GitHub y, si hay una versión nueva, abre `ui/views/update_dialog.py` con las novedades y los botones **Actualizar ahora** / **Cancelar**. Actualizar descarga el instalador, verifica su SHA-256 y lo lanza en modo silencioso con elevación (`services/update_service.py`); Inno Setup reemplaza los archivos y relanza la app conservando la BD. Cancelar guarda `actualizaciones_omitir_hasta` un día. En modo desarrollo (sin `sys.frozen`) no se instala: solo se ofrece ver el release en GitHub.

## Funcionalidad requerida
- En la pantalla principal debe aparecer un input de búsqueda por nombre y apellido completo (también por celular), sin autocompletado; una sola tabla muestra el nombre completo, el inicio/fin de la última membresía y un check (✓) si el miembro ya marcó asistencia hoy (celda vacía si no); al hacer clic en los encabezados se ordena por esa columna y el orden se conserva entre sesiones. La tabla no aplica colores por estado: colorear solo una celda del Treeview exige otra tabla, lo que rompía la selección y el acceso al detalle.
- Pantalla para ver detalles de un miembro y marcar su asistencia; incluye eliminar el miembro y todos sus registros con confirmación. Muestra las anotaciones del miembro cuando tiene. Al lado de las pestañas de Membresías y Asistencias (70% tablas / 30% calendario) se muestra un calendario compacto (`ui/widgets/member_calendar.py`) que pinta los días de la **membresía vigente** en amarillo (`theme.CALENDARIO_MEMBRESIA`, color principal de la app) y las asistencias en verde, con la asistencia por encima de la membresía cuando coinciden. No hay color de solapamiento ni se pintan membresías pasadas o futuras. Solo muestra los meses de la membresía vigente (abre en el mes actual); si no hay membresía vigente, muestra únicamente el mes actual.
- Vista de calendario completa para consultar vigencias de membresías y asistencias de todos los miembros: no se muestra en la navegación principal.
- Alta de miembros: nombre, apellido, celular (opcional), tipo (`estudiante` o `personal`) y anotaciones (opcional, texto libre), con `personal` seleccionado por defecto. Las anotaciones se pueden editar y se ven en el detalle.
- Validación de asistencias (check-in de un miembro con membresía vigente).
- Se podran agregar mas tipos de membresia o modificar las ya existentes
- El orden de los tipos de membresía se define con drag & drop en su tabla y se respeta en el combobox “Tipo:” del diálogo de nueva membresía.
- El alta de membresía incluye un botón “Calendario” con selector mensual implementado en `ui/widgets/date_picker.py` usando solo Tkinter; al elegir una fecha se actualiza el resumen de fin y precio. El campo reutilizable entry + botón de calendario vive en `ui/widgets/date_field.py`.
- Panel `Membresías` (`ui/views/memberships.py`) junto a “Inicio” en la navegación: lista las membresías del mes seleccionado con el código único (`NOV26-1`), el nombre y apellido del miembro juntos, tipo, inicio, fin, precio pagado y estado (`VIGENTE`, `FUTURA`, `VENCIDO`). Incluye búsqueda por miembro, tipo o código, paginación por mes y año (de `fecha_inicio`) desde el mes más antiguo con membresías hasta el más nuevo, abriendo siempre en el mes actual, y la tabla siempre ordenada por código de forma descendente (los encabezados de las demás columnas no ordenan ni persisten). Doble clic o “Ver detalle” abre el detalle del miembro; también elimina con confirmación y edita solo las fechas de inicio y fin (`ui/views/membership_dates.py`, con `membership_service.actualizar_fechas()`).
- Cada membresía tiene un código único con formato `NOV26-1`: 3 letras del mes + 2 dígitos del año + secuencia por mes/año, calculado con `utils/membership_code.py` a partir de su `fecha_inicio` al crearla. La migración `_migrar_codigo_membresias()` de `database/schema.py` agrega la columna `codigo`, genera los códigos de las membresías existentes una sola vez (numerando por `fecha_inicio`) y crea el índice único `idx_membresias_codigo`. Editar fechas no cambia el código.


## Validaciones
- Nombres y apellidos todo en mayúscula (solo letras, sin límite de palabras) (validar)
- El celular es opcional; si se proporciona debe tener 9 dígitos y empezar con 9.
- Se puede crear una membresía nueva aunque el miembro tenga una vigente (renovación anticipada); solo se bloquea si ya tiene una **futura** (`fecha_inicio > hoy`). Si hay una vigente, el diálogo propone como inicio el día siguiente a su `fecha_fin` y no permite fechas anteriores a esa fecha (`membership_service.fecha_minima_inicio()`). Sin membresía vigente se permiten fechas antiguas para registros históricos.
- En el detalle, "Marcar asistencia" (estilo `Acento.TButton`, en la barra superior) se habilita solo con membresía vigente y cuando el miembro aún no registró asistencia hoy; una sola asistencia por día. Al marcarla, la pestaña "Asistencias" (oculta junto a "Membresías") se muestra con el registro de hoy. "Nueva membresía" se habilita solo si no hay membresía futura (puede haber una vigente).

## Modelo de datos mínimo
- `miembros`: id, nombre, apellido, celular, tipo (`estudiante`/`personal`), `anotaciones` (texto opcional, `''` por defecto).
- `tipos_membresia`: id, nombre, duracion_dias, precio, precio_estudiante, descripcion, activa, `orden` (posición elegida con drag & drop).
- `membresias`: id, `codigo` único (`NOV26-1`), id_miembro, fecha_inicio, fecha_fin.
- `asistencias`: id, id_miembro, fecha_hora.
- Regla de validación: la membresía es vigente cuando `fecha_inicio <= hoy <= fecha_fin`.
- Membresias validas: 
    1/2 mes (30 soles)
    1 mes (60 soles) (40 soles estudiantes) (mas pedida)
    3 meses (150 soles)
    6 meses (250 soles) + 1 mes gratis

## Verificación
- Aún no hay suite de pruebas ni lint. Comprobación mínima: `python -m py_compile main.py` y ejecutar `python main.py` verificando que se crea la BD.
