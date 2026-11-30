# AGENTS.md

## Estado del repositorio
- Repo inicializado: ya existe la estructura base; aún no hay suite de pruebas ni lint.
- Proyecto: **Imperium Fitness**, app de escritorio para validar membresías de gimnasio. La carpeta del repo es `imperium-fitnes` (sin la "s" en *fitness*); no la renombres.

## Comportamiento
- Para cada peticion asegurate de crear un commit con git add . que resuma lo que se hizo asegurate de que este escrito en español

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
- `build.py` genera `version.txt` con los recursos de versión de Windows y llama a PyInstaller con `--version-file`. Compila en modo `onedir` en `dist/Imperium Fitness/` y escribe `installer.iss` apuntando a esa carpeta como `Source`. En el ejecutable, la BD se crea en `%APPDATA%/Imperium Fitness/` (Program Files no es escribible).
- El orden de ordenación elegido en la tabla principal se persiste en la tabla `preferencias` de la BD mediante `preference_repository`. El orden de los tipos de membresía se persiste en `tipos_membresia.orden`.

## Funcionalidad requerida
- En la pantalla principal debe aparecer un input de búsqueda por nombre y apellido completo (también por celular), sin autocompletado; una sola tabla muestra el nombre completo, el inicio/fin de la última membresía y un check (✓) si el miembro ya marcó asistencia hoy (celda vacía si no); al hacer clic en los encabezados se ordena por esa columna y el orden se conserva entre sesiones. La tabla no aplica colores por estado: colorear solo una celda del Treeview exige otra tabla, lo que rompía la selección y el acceso al detalle.
- Pantalla para ver detalles de un miembro y marcar su asistencia; incluye eliminar el miembro y todos sus registros con confirmación.
- Calendario para consultar vigencias de membresías y asistencias: no se muestra en la navegación principal ni en el detalle del miembro (la opción del detalle fue eliminada a pedido).
- Alta de miembros: nombre, apellido, celular (opcional) y tipo (`estudiante` o `personal`), con `personal` seleccionado por defecto.
- Validación de asistencias (check-in de un miembro con membresía vigente).
- Se podran agregar mas tipos de membresia o modificar las ya existentes
- El orden de los tipos de membresía se define con drag & drop en su tabla y se respeta en el combobox “Tipo:” del diálogo de nueva membresía.
- El alta de membresía incluye un botón “Calendario” con selector mensual implementado en `ui/widgets/date_picker.py` usando solo Tkinter; al elegir una fecha se actualiza el resumen de fin y precio.
- El icono del botón Calendario viene del SVG del usuario, copiado en `static/calendar.svg`; no se dibuja por código. Tkinter 8.6 no renderiza SVG, así que se usa `static/calendar.png` (rasterización de ese SVG, blanco sobre fondo transparente). El botón va pegado al entry y ambos llevan borde blanco de 1 px con alturas igualadas (`Fecha.TEntry` e `IconoCalendario.TButton`). `RUTA_CALENDARIO` y `build.py` empaquetan ambos recursos.

## Validaciones
- Nombres y apellidos todo en mayuscula (2 nombres, 2 apellidos como maximo) (validar)
- El celular es opcional; si se proporciona debe tener 9 dígitos y empezar con 9.
- Solo se crea una membresía nueva si el miembro no tiene membresía o si la existente ya expiró (`fecha_fin < hoy`).
- En el detalle, "Marcar asistencia" (estilo `Acento.TButton`) se habilita solo con membresía vigente y cuando el miembro aún no registró asistencia hoy; una sola asistencia por día. "Nueva membresía" se habilita solo si no hay membresía vigente ni futura.

## Modelo de datos mínimo
- `miembros`: id, nombre, apellido, celular, tipo (`estudiante`/`personal`).
- `tipos_membresia`: id, nombre, duracion_dias, precio, precio_estudiante, descripcion, activa, `orden` (posición elegida con drag & drop).
- `membresias`: id, id_miembro, fecha_inicio, fecha_fin.
- `asistencias`: id, id_miembro, fecha_hora.
- Regla de validación: la membresía es vigente cuando `fecha_inicio <= hoy <= fecha_fin`.
- Membresias validas: 
    1/2 mes (30 soles)
    1 mes (60 soles) (40 soles estudiantes) (mas pedida)
    3 meses (150 soles)
    6 meses (250 soles) + 1 mes gratis

## Verificación
- Aún no hay suite de pruebas ni lint. Comprobación mínima: `python -m py_compile main.py` y ejecutar `python main.py` verificando que se crea la BD.
