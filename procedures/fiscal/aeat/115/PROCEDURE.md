# Modelo 115 — retenciones por arrendamientos urbanos

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Ordenar información de retenciones ligadas a arrendamientos urbanos. El andamiaje no calcula retenciones ni aplica tipos verificados.

## Entradas

Periodo, referencia de cliente anonimizada y registros de inmuebles o pagos ya sanitizados.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Borrador local de andamiaje, sin cálculo, con auditoría.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar cliente, inmuebles de trabajo y periodo.
2. Comprobar que direcciones e identificadores pasaron por el airlock.
3. No usar el borrador como liquidación verificada.
4. Registrar la revisión humana.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
