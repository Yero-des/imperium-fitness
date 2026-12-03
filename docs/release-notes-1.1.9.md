# Imperium Fitness 1.1.9 — Notas de la versión

**Fecha:** 3 de diciembre de 2026

## Novedades principales

- **Actualizaciones automáticas desde GitHub:** al abrir la aplicación se consulta en segundo plano el último release mediante la API pública (`releases/latest`) usando solo `urllib`. Si hay una versión nueva se abre `ui/views/update_dialog.py` con las novedades del release y los botones **Actualizar ahora** y **Cancelar**.
- **Instalador y publicación:** `build.py` genera `version.txt` con los recursos de versión de Windows y compila con PyInstaller en modo `onedir` en `dist/Imperium Fitness/`. El instalador se escribe en `dist/installer/ImperiumFitness-Setup-<versión>.exe` y usa un `AppId` fijo, por lo que actualiza la instalación existente. GitHub Actions (`.github/workflows/release.yml`) compila y publica el instalador al subir un tag `vX.Y.Z`; el workflow falla si el tag no coincide con `config.constants.VERSION`.
- **Descarga verificada:** se descarga el primer asset `.exe` del release, se comprueba su tamaño y el SHA-256 publicado por GitHub, y se lanza en modo silencioso con elevación (`services/update_service.py`). Inno Setup reemplaza los archivos y relanza la aplicación conservando la base de datos en `%APPDATA%/Imperium Fitness/`.
- **Postergar avisos:** al cancelar el diálogo se guarda la preferencia `actualizaciones_omitir_hasta` para no volver a avisar durante un día.
- **Modo desarrollo:** si la app no corre desde el paquete de PyInstaller (sin `sys.frozen`), no se instala automáticamente: el diálogo solo ofrece **Ver en GitHub**.
- **Nuevo panel “Membresías”** en la navegación principal, con todas las membresías registradas y su información: código único, miembro (nombre y apellido juntos), tipo, fecha de inicio, fecha de fin, precio pagado y estado (`VIGENTE`, `FUTURA` o `VENCIDO`).
- **Paginación por mes y año** en el panel de Membresías: recorre desde el mes más antiguo con membresías hasta el más nuevo, e incluye siempre el mes actual como página inicial. Se navega con los botones Anterior/Siguiente o eligiendo el mes directamente.
- **Código único por membresía** con formato `NOV26-1` (3 letras del mes + 2 dígitos del año + secuencia por mes/año), generado a partir de la fecha de inicio. Se muestra como primera columna y el buscador permite filtrarlo.
- **Campo opcional de Anotaciones** en el alta y la edición de miembros, visible en el detalle del miembro cuando tiene contenido.
- **Autocompletado por DNI:** al escribir los 8 dígitos se completan automáticamente el nombre y el apellido.

## Mejoras

- La tabla del panel Membresías se ordena **siempre por código de forma descendente**, sin depender de la columna elegida ni de preferencias guardadas.
- El buscador del panel Membresías permite encontrar membresías por miembro, tipo o código, y se ajusta a los meses que tienen resultados.
- Resumen dinámico por página: mes consultado, cantidad de membresías y cuántas están vigentes hoy.
- Doble clic (o el botón “Ver detalle”) abre el detalle del miembro; también se puede eliminar la membresía con confirmación y editar únicamente sus fechas de inicio y fin.
- **Renovación anticipada:** se puede registrar una nueva membresía aunque la actual esté vigente. Solo se bloquea si el miembro ya tiene una membresía futura (aún no iniciada).
- Si existe una membresía vigente, el diálogo propone como fecha de inicio el **día siguiente a su fecha de fin** y no acepta fechas anteriores a esa fecha. Si el miembro no tiene membresía vigente (ninguna o solo vencidas), se permiten fechas antiguas para registrar membresías históricas.
- Las **membresías futuras** se identifican como `FUTURA` en la tabla de Inicio y en el detalle del miembro (cabecera y pestaña “Membresías”), en lugar de mostrarse como `VENCIDO`. El check-in sigue habilitado solo con membresía vigente.
- El diálogo de nueva membresía y el de edición de fechas comparten el mismo campo de fecha con botón de calendario, manteniendo apariencia y alineación consistentes.
- El botón “Marcar asistencia” conserva su estilo destacado y, al registrar el check-in, abre automáticamente la pestaña “Asistencias”.
- Los combobox usan fondo, borde y flecha con contraste alto para facilitar la lectura.
- Se mantienen la validación de nombres en mayúsculas sin límite de palabras, el celular opcional de 9 dígitos que empieza con 9 y una sola asistencia por día.

## Correcciones

- Las membresías con `fecha_inicio` posterior a hoy ya no aparecen como vencidas: ahora se muestran como `FUTURA` en Inicio y en el detalle del miembro.
- El área de texto de Anotaciones muestra un borde claro de 1 píxel, igual al resto de los campos, en lugar del borde negro anterior.
- Se eliminó la preferencia antigua de orden de la tabla de Membresías, que ya no se utiliza.

## Notas técnicas

- Actualización sin pérdida de datos: las migraciones agregan la columna de anotaciones, generan los códigos de las membresías existentes una sola vez y limpian la preferencia de orden obsoleta. Editar las fechas de una membresía no cambia su código.
- El actualizador usa únicamente la biblioteca estándar (`urllib`, `hashlib`, `ctypes`), sin dependenciasexternas en tiempo de ejecución; la compilaciónusa PyInstaller e Inno Setup.
- Compatible con bases de datos creadas en versiones anteriores; la base se actualiza automáticamente al iniciar la aplicación.