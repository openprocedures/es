# Aviso legal y límites de uso

**Esto no es asesoramiento fiscal, jurídico, laboral ni contable.** OpenProcedures España es una herramienta local de preparación de borradores. No sustituye a un profesional habilitado, a una gestoría ni a una asesoría.

## Revisión humana obligatoria

Toda salida de esta versión lleva `draft_only: true` y el sello `DRAFT — PENDING HUMAN REVIEW`. Una persona responsable debe revisar el borrador antes de cualquier uso profesional o de cualquier presentación ante la AEAT u otra administración.

La herramienta:

- no presenta declaraciones;
- no firma con certificado digital ni con Cl@ve;
- no llama a la Sede Electrónica;
- no garantiza que un tipo, una casilla o un umbral sigan vigentes el día de la presentación.

## Estado de verificación

Algunas reglas de `rules/2026-2027/` citan fuentes oficiales y tienen tests. Otras permanecen `unverified`. Una regla solo puede marcarse `verified` si hay cita y tests superados. Aunque una regla esté citada, el resultado sigue siendo un borrador. La matriz vigente está en `VERIFICATION.md`.

`liability_backed` es `false`. No hay cobertura de responsabilidad civil asociada a la salida.

## Alcance de la Fase 1

Solo autónomos de servicios en territorio común, estimación directa simplificada, IVA general y sin empleados. Quedan fuera, entre otros: Canarias (IGIC), País Vasco (TicketBAI), Navarra, módulos, prorrata, recargo de equivalencia, sociedades, OSS/IOSS, nóminas, Modelo 200 y declaraciones anuales.

Si el contexto está fuera de alcance, el motor devuelve `OUT_OF_SCOPE` y no emite cifras fiscales.

## Datos personales

No subas facturas reales, NIF/NIE/CIF, IBAN ni extractos bancarios a incidencias o pull requests. El tratamiento de datos de clientes es local. Consulta `SECURITY.md`.

## Plantillas de cumplimiento

Los ficheros de `compliance/` son borradores iniciales. No son asesoramiento jurídico ni una aprobación de la AEPD u otro organismo.
