# Modelo 130 — pago fraccionado de IRPF

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Preparar un expediente de trabajo para un pago fraccionado de IRPF en estimación. El andamiaje no calcula el pago ni aplica reducciones verificadas.

## Entradas

Periodo, referencia de cliente anonimizada y notas o registros de trabajo.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Borrador local de andamiaje, sin importe calculado, con auditoría.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar cliente, actividad y periodo.
2. Verificar que no hay identificadores en claro.
3. No usar el borrador como pago fraccionado calculado.
4. Dejar constancia de la revisión humana.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
