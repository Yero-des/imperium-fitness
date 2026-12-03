# Imperium Fitness 1.2.0 — Notas de la versión

**Fecha:** 3 de diciembre de 2026

## Novedades principales

- **Calendario del miembro en el detalle:** junto a las pestañas de Membresías y Asistencias (70% tablas / 30% calendario) se muestra un calendario mensual. Los días de la membresía vigente se pintan en **amarillo** (el color principal de la aplicación) y las asistencias en **verde**.
- **La asistencia tiene prioridad:** si un día coincide con la membresía y además tiene asistencia registrada, se muestra el verde de la asistencia. Ya no existe un color de solapamiento.
- **Navegación acotada:** el calendario abre en el mes actual y permite recorrer desde el mes de inicio de la primera membresía hasta el de fin de la última, incluyendo siempre el mes actual. Si el miembro no tiene membresías, solo se muestra el mes actual (con las asistencias que haya).

## Mejoras

- Solo se pinta la membresía **vigente**; las membresías pasadas o futuras no colorean el calendario.
- La leyenda muestra el tipo de la membresía vigente y la asistencia, y se reconstruye cuando cambian los datos.
- Los botones Anterior/Siguiente se deshabilitan al llegar a los extremos del rango disponible.

## Correcciones

- Se corrigió el desfase de una semana que hacía que algunos meses comenzaran mostrando días como 4 o 7: las semanas de `calendar.monthcalendar` ahora se pintan una fila debajo de la cabecera de días.
- Se aplicó la misma corrección al calendario completo de vigencias.

## Notas técnicas

- El color de la membresía se define en `theme.CALENDARIO_MEMBRESIA` (igual a `ACENTO`) y el de la asistencia en `theme.CALENDARIO_ASISTENCIA`.
- El widget `ui/widgets/member_calendar.py` recibe únicamente la membresía vigente, las fechas de asistencia y los límites de navegación.
