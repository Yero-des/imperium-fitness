# Imperium Fitness 1.2.2 — Notas de la versión

**Fecha:** 7 de diciembre de 2026

## Novedades principales

- **Exportar e importar base de datos (.db):** desde el menú **Datos** se puede exportar una copia de la base de datos o importar un archivo `.db` para reemplazar los datos actuales.
- **Búsqueda por cualquier dato en Inicio y Membresías:** el buscador filtra por los datos visibles de la tabla (miembro, celular, tipo, estado, fechas, código, etc.). En Membresías, el precio se busca únicamente por número (por ejemplo `60` o `60.00`).
- **Barra de menú y actualización manual:** se agregó barra de menú con **Datos** y **Ayuda**. Desde “Buscar actualizaciones...” o el botón pequeño **Actualizar** se puede volver a comprobar si hay una nueva versión.

## Mejoras

- La tabla de membresías del detalle del miembro ahora muestra también el **código** de la membresía.
- El diálogo de actualización cambió el botón **Cancelar** por **Preguntar más tarde** para dejar más claro que el aviso se volverá a mostrar después.
- La importación valida que el archivo sea una base SQLite compatible (tablas y columnas mínimas), crea un respaldo automático antes de reemplazar y ejecuta migraciones para compatibilizar bases de versiones anteriores o futuras.
- El calendario del detalle muestra únicamente los meses de la **membresía vigente**; si no hay membresía vigente, muestra solo el mes actual.

## Notas técnicas

- La validación de importación exige el contrato mínimo de tablas `miembros`, `tipos_membresia`, `membresias` y `asistencias` con sus columnas base; columnas extra o migrables no bloquean la importación.
- Antes de importar se genera un respaldo `imperium_fitness.respaldo-YYYYMMDD-HHMMSS.db` y se limpian archivos WAL/SHM para evitar mezclar estados.
