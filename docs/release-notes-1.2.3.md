# Imperium Fitness 1.2.3 — Notas de la versión

**Fecha:** 7 de diciembre de 2026

## Novedades principales

- **Búsqueda de Inicio más rápida:** el buscador ya no consulta la base de datos en cada tecla. Ahora carga los datos una sola vez y filtra en memoria, eliminando el retraso al escribir y borrar. Sigue filtrando por todas las columnas: miembro, celular, tipo, estado, asistencia y las fechas de la última membresía.
- **Exportar e importar base de datos (.db):** desde el menú **Datos** se puede exportar una copia de la base de datos o importar un archivo `.db` para reemplazar los datos actuales.
- **Búsqueda por cualquier dato en Inicio y Membresías:** el buscador filtra por los datos visibles de la tabla (miembro, celular, tipo, estado, fechas, código, etc.). En Membresías, el precio se busca únicamente por número (por ejemplo `60` o `60.00`).
- **Barra de menú y actualización manual:** se agregó barra de menú con **Datos** y **Ayuda**. Desde “Buscar actualizaciones...” o el botón pequeño **Actualizar** se puede volver a comprobar si hay una nueva versión.

## Mejoras

- La tabla de membresías del detalle del miembro ahora muestra también el **código** de la membresía.
- El diálogo de actualización cambió el botón **Cancelar** por **Preguntar más tarde** para dejar más claro que el aviso se volverá a mostrar después.
- La importación valida que el archivo sea una base SQLite compatible (tablas y columnas mínimas), crea un respaldo automático antes de reemplazar y ejecuta migraciones para compatibilizar bases de versiones anteriores o futuras.
- El calendario del detalle muestra únicamente los meses de la **membresía vigente**; si no hay membresía vigente, muestra solo el mes actual.

## Correcciones

- **Retraso al escribir o borrar en la búsqueda de Inicio:** antes se ejecutaban dos consultas por miembro en cada pulsación de tecla. Ahora las membresías vigentes y las últimas membresías se obtienen con consultas masivas, y el filtro se aplica en memoria sin tocar la base de datos.

## Notas técnicas

- La validación de importación exige el contrato mínimo de tablas `miembros`, `tipos_membresia`, `membresias` y `asistencias` con sus columnas base; columnas extra o migrables no bloquean la importación.
- Antes de importar se genera un respaldo `imperium_fitness.respaldo-YYYYMMDD-HHMMSS.db` y se limpian archivos WAL/SHM para evitar mezclar estados.
- Se agregaron `membership_repository.vigentes_por_miembro()` y `membership_repository.ultimas_por_miembro()` para resolver ambas consultas en una sola operación cada una.
- La vista de Inicio cachea las filas al abrirse; como la vista se recrea al navegar, los datos se refrescan automáticamente al volver a ella.
