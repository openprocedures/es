# Matriz de verificación normativa

Fecha de consulta: 2026-12-27.  
Una regla solo figura como `verified` si se consultó una fuente oficial, se cita la norma o página con fecha y enlace, y hay tests superados. El resultado sigue siendo Draft-Only. `liability_backed` permanece en `false`.

## Verificado

| Bloque | Estado | Fuentes consultadas |
| --- | --- | --- |
| Tipos de IVA 21 / 10 / 4 y suplidos | verified | Ley 37/1992 arts. 90, 91 y 78.Tres.3º; AEAT tipos impositivos |
| Casillas 303 de Fase 1 | verified | Instrucciones AEAT 303 2026; imagen del modelo en el Manual práctico IVA 2026 |
| Modelo 130, 20 por ciento, minoración y plazos | verified | Instrucciones AEAT modelo 130, actualizadas el 11/09/2026 |
| Gastos de difícil justificación 1T-3T 2026 y 2027 | verified | Art. 30.2ª RD 439/2007; Ley 35/2006 art. 30.2.4ª |
| Gastos de difícil justificación 4T 2026 | verified | RDL 43/2026 DA 67ª LIRPF; convalidación BOE-A-2026-27040; AEAT novedades 2026 |
| Modelo 111 casillas 07, 08, 09, 28 y 30 | verified | Instrucciones AEAT modelo 111 |
| Modelo 115 casillas 01 a 05 y retención 19 por ciento | verified | Diseño de registro AEAT 115 v1.2; art. 100 RD 439/2007 |
| Exclusiones legales del 115 | verified | Art. 75.3.g RD 439/2007; AEAT rentas no sometidas a retención |
| Umbral y importe 347 | verified | AEAT obligados e importe de operaciones del 347 |
| Diseño de registro, claves y desglose trimestral 347 | verified | Diseños lógicos AEAT 347, ejercicio 2025 y siguientes; Orden HAC/1431/2025 |
| Claves 349 y periodicidad | verified | Manual práctico IVA 2026; instrucciones AEAT modelo 349 |
| Casillas 036 de Fase 1: 510, 701, 721, 702, 722 | verified | Guía práctica AEAT del modelo 036, capítulos 6 y 9 |
| RETA 2026, tramos y tipos | verified | Orden PJC/297/2026 arts. 18 y 37; Seguridad Social |
| Retenciones profesionales 15 / 7 y alquiler 19 | verified | Cuadro AEAT 2026; art. 100 RD 439/2007 |
| Redondeo half-up a dos decimales | verified | Ley 46/1998 art. 11; instrucciones AEAT modelo 130 |
| Calendario trimestral y 347 | verified | Instrucciones AEAT 303, 130, 111; procedimiento 115; plazos 347 |
| Clasificación conservadora de gastos | verified | Ley 35/2006 arts. 28 y 30; Ley 27/2014 art. 15 |

## Permanece unverified

| Bloque | Motivo | ¿Bloquea la publicación? |
| --- | --- | --- |
| Impreso 036 completo | Solo se verificó el subconjunto de Fase 1. Identificación, IAE, ROI y el resto de casillas las cumplimenta el profesional en la Sede. | No, si el alta sigue fuera de la herramienta y con revisión humana. |
| Aplicación automática de exclusiones 115 | Las exclusiones están citadas, pero dependen del año, de la acreditación IAE o del caso. El motor no las aplica solo. | No. |
| Generación del fichero 347 | El diseño está citado; el motor no emite el fichero de 500 posiciones ni reidentifica NIF. | No. |
| Decisión automática de periodicidad 349 | La regla está citada; faltan los cuatro trimestres previos para decidirla en el motor. | No. |
| RETA 2027 | Hay remisión normativa y MEI del 1 por ciento, pero no hay Orden de cotización 2027 ni tope máximo publicado para los tramos 11 y 12. El motor no emite tabla ni cuota. | No para un borrador 2026. Sí para cualquier cifra RETA 2027. |
| Simulador autónomo frente a SL | El IRPF anual y el Modelo 200 están fuera de la Fase 1. No hay comparación fiscal verificable. | No. |
| Tipo cero en casillas 150 a 152 del 303 | El tipo 0 por ciento existe; esas casillas no se calculan en Fase 1. | No, mientras el alcance no las use. |
| Metadatos globales de `manifest.json` | No hay un único identificador BOE que cubra todo el repositorio. `last_verified_boe_id` sigue `null`. | No. |
| Plantillas `compliance/` | Contrastadas con el comportamiento local y con el RGPD y el Reglamento europeo de IA. No hay revisión jurídica profesional. | No, si se mantienen como borrador. |

## Gastos que siguen exigiendo revisión humana

Vehículo, combustible, suministros de vivienda, comidas, atenciones a clientes y dietas permanecen `yellow`. El motor no adivina el porcentaje de afectación ni los deduce solo.

## Correcciones respecto de la Fase 1 integrada

- El 10 por ciento y el tope de 3.000 euros de gastos de difícil justificación se aplican al 4T de 2026, no a los pagos 1T a 3T.
- La cuota RETA 2026 orientativa incluye cese de actividad (0,90 por ciento) y formación profesional (0,10 por ciento), además de contingencias comunes, profesionales y MEI.
- Las casillas 69 y 71 del 303 se etiquetan según la imagen oficial de 2026.
