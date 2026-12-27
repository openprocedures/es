# Guía paso a paso — Modelo 036

**DRAFT — PENDING HUMAN REVIEW.** Las casillas concretas del impreso 036 siguen `unverified`. Esta guía no presenta el alta.

Fuente de trabajo: guía práctica AEAT de cumplimentación del modelo 036, capítulo de retenciones. La matriz de obligaciones de Fase 1 es una ayuda, no un impreso cumplimentado.

## Alta rápida en local

1. Ejecuta `python3 -m openprocedures_es onboard --answers data/synthetic/onboarding_answers.json`.
2. Responde las ocho preguntas cerradas de `rules/2026-2027/modelo_036.yaml`.
3. Si alguna respuesta saca el caso de Fase 1, el motor devuelve `OUT_OF_SCOPE` y no emite cifras.
4. El JSON resultante es un `business_context` sin NIF, correo ni IBAN.

## Presentación manual con FNMT o Cl@ve

1. El alta o modificación censal se presenta fuera de esta herramienta, con certificado FNMT o Cl@ve.
2. El alta en RETA y la inscripción en el ROI también quedan fuera.
3. No copies datos personales del 036 a una incidencia pública.

## Matriz de obligaciones a revisar

- Siempre en alcance: modelo 303 y modelo 130.
- Si pagas retenciones profesionales: modelo 111.
- Si pagas alquiler urbano con retención: modelo 115.
- Si hay ROI y operaciones intracomunitarias: modelo 349.
- Si alguna contraparte supera 3.005,06 euros anuales: modelo 347.

## Casillas del impreso

Las casillas concretas del 036 no se han verificado una a una. Quedan `unverified — requires human tax review before v0.1.0 tag`. El profesional las cumplimenta en la Sede con la guía oficial vigente.

## Comprobaciones humanas

1. Confirma territorio común, persona física, IVA general, estimación directa simplificada y ausencia de empleados.
2. Firma y presenta solo tras revisión profesional.
