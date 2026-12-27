# Guía paso a paso — Modelo 036

**DRAFT — PENDING HUMAN REVIEW.** El impreso 036 completo sigue `unverified`. Esta guía no presenta el alta.

Fuente de trabajo: guía práctica AEAT de cumplimentación del modelo 036. Las casillas 510, 701, 721, 702 y 722 del subconjunto de Fase 1 están citadas. La matriz de obligaciones es una ayuda, no un impreso cumplimentado.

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

Subconjunto de Fase 1 citado en la guía AEAT:

- Casilla 510: alta o baja en IVA régimen general.
- Casillas 701 y 721: obligación y fecha de retenciones de actividades económicas, modelo 111.
- Casillas 702 y 722: obligación y fecha de retenciones por arrendamiento urbano, modelo 115.
- Casilla 700: retenciones del trabajo; la Fase 1 rechaza empleados.

El resto del impreso 036 (identificación, IAE, ROI y demás casillas) sigue `unverified`. El profesional las cumplimenta en la Sede con la guía oficial vigente.

## Comprobaciones humanas

1. Confirma territorio común, persona física, IVA general, estimación directa simplificada y ausencia de empleados.
2. Firma y presenta solo tras revisión profesional.
