# Guía paso a paso — Modelo 347

**DRAFT — PENDING HUMAN REVIEW.** Esta guía no presenta el modelo.

Fuente: AEAT, obligados del modelo 347, umbral 3.005,06 euros anuales, IVA incluido, por contraparte. El diseño de registro campo a campo del 347 no se ha verificado aquí y queda `unverified`.

## Antes de abrir la Sede

1. Conserva la misma sal local entre trimestres. El motor agrega por `sha256(sal + NIF normalizado)`.
2. Un trimestre aislado no cierra la obligación anual.
3. Reidentifica en local a cada tercero cuyo hash supere el umbral. No pegues NIF en una incidencia pública.
4. El 347 se presenta en febrero del año siguiente.

## Presentación manual con FNMT o Cl@ve

1. Entra en la Sede Electrónica con certificado FNMT o Cl@ve, fuera de esta herramienta.
2. Abre el Modelo 347 del ejercicio declarado.
3. Traslada solo las contrapartes que el profesional haya reidentificado y revisado.

## Contenido a transcribir

- Identificación del declarante: fuera de esta herramienta, en la Sede.
- Relación de terceros: una línea por contraparte que supere 3.005,06 euros anuales con IVA.
- Importe anual: suma de `total_eur` del libro, IVA incluido, suplidos incluidos en el total de factura.
- Desglose trimestral del impreso: `unverified` en este repositorio; el profesional lo completa en la Sede si el diseño vigente lo exige.
- Claves de operación del 347: `unverified`; no se inventan aquí.

## Comprobaciones humanas

1. Cruza el umbral con los libros de emitidas y recibidas del año natural.
2. Excluye, si procede, operaciones que deban ir solo al 349, con criterio profesional.
3. Firma y presenta solo tras revisión profesional.
