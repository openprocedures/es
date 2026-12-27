# Modelo 349 — operaciones intracomunitarias

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Ordenar operaciones intracomunitarias de trabajo para revisión. El andamiaje no clasifica operaciones ni aplica reglas verificadas.

## Entradas

Periodo, referencia de cliente anonimizada y registros de operaciones ya sanitizados.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Borrador local de andamiaje, sin recapitulativa calculada, con auditoría.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar cliente y periodo.
2. Comprobar la anonimización de contrapartes.
3. No tratar el borrador como declaración recapitulativa verificada.
4. Completar la revisión humana.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
