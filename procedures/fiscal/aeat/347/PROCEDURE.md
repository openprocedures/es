# Modelo 347 — operaciones con terceras personas

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Ordenar relaciones de operaciones con terceros para revisión. El andamiaje no aplica umbrales ni reglas de inclusión verificadas.

## Entradas

Ejercicio de trabajo, referencia de cliente anonimizada y relaciones de terceros ya sanitizadas.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Borrador local de andamiaje, sin declaración anual calculada, con auditoría.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar cliente y ejercicio.
2. Comprobar que los terceros aparecen solo como tokens o datos sintéticos.
3. No aplicar umbrales inventados ni tratar el borrador como declaración verificada.
4. Completar la revisión humana.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
