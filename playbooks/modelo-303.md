# Guía paso a paso — Modelo 303

**DRAFT — PENDING HUMAN REVIEW.** Esta guía no presenta el modelo. La presentación queda fuera de OpenProcedures.

Fuente de casillas: instrucciones AEAT del modelo 303, ejercicio 2026, y Manual práctico IVA 2026. Las casillas de recargo, prorrata y ventanilla única no se transcriben: el control de alcance las rechaza.

## Antes de abrir la Sede

1. Ejecuta el motor en local y abre `resumen_casillas.md` y el JSON del borrador.
2. Confirma `draft_only: true` y revisa los gastos `yellow`.
3. Comprueba que no quedan NIF, IBAN, correos ni teléfonos en el borrador.

## Presentación manual con FNMT o Cl@ve

1. Entra en la Sede Electrónica de la AEAT con certificado FNMT o Cl@ve, fuera de esta herramienta.
2. Abre el Modelo 303 del ejercicio y del trimestre del borrador.
3. Identifícate como profesional habilitado. No pegues el certificado en una incidencia pública.

## Casillas a transcribir

Régimen general, tipos verificados:

- Casillas 01, 02 y 03: base, tipo 4 por ciento y cuota.
- Casillas 04, 05 y 06: base, tipo 10 por ciento y cuota.
- Casillas 07, 08 y 09: base, tipo 21 por ciento y cuota.
- Casillas 14 y 15: modificación de bases y de cuotas, incluidas rectificativas.
- Casilla 27: total de cuota devengada del subconjunto de Fase 1.
- Casillas 28 y 29: IVA deducible de operaciones interiores corrientes.
- Casillas 30 y 31: IVA deducible de bienes de inversión interiores.
- Casilla 45: total a deducir.
- Casilla 46: resultado del régimen general.
- Casilla 59: prestaciones intracomunitarias de servicios. Crúzala con el 349 si hay ROI.
- Casillas 64, 66, 69 y 71: suma de resultados, atribución al Estado, resultado de la autoliquidación y resultado de la liquidación. En el flujo simplificado, 69 y 71 coinciden con 66 si no hay compensación de periodos anteriores.

## Comprobaciones humanas

1. Los suplidos no están en la base ni en la cuota.
2. Una factura en USD o GBP usa el tipo de cambio explícito del libro.
3. Las zonas grises (vehículo, vivienda, comidas, atenciones) no se han deducido solas.
4. Firma y presenta solo si el profesional está de acuerdo.

Plazo orientativo: instrucciones AEAT 303 2026. El 4T cierra el 30 de enero. El motor no calcula el calendario laboral.
