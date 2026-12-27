# Modelo 111 — retenciones e ingresos a cuenta

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Ordenar información de retenciones de trabajo personal o profesional. El andamiaje no calcula retenciones ni aplica tipos verificados.

## Entradas

Periodo, referencia de cliente anonimizada y registros de trabajo ya sanitizados.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Borrador local de andamiaje, sin cálculo de retenciones, con auditoría.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar cliente y periodo.
2. Comprobar la anonimización de perceptores e identificadores.
3. No tratar el borrador como declaración de retenciones verificada.
4. Completar la revisión humana antes de cualquier paso oficial.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
