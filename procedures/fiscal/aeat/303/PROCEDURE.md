# Modelo 303 — autoliquidación de IVA

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Ordenar información de trabajo para una autoliquidación de IVA. El andamiaje no calcula cuotas, prorratas ni resultados verificados.

## Entradas

Periodo de trabajo, referencia de cliente anonimizada y registros sintéticos o ya sanitizados.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Borrador local de andamiaje, sin liquidación, con auditoría y lista de revisión humana.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar cliente y periodo de trabajo.
2. Comprobar que el airlock eliminó identificadores en claro.
3. No interpretar el borrador como una liquidación de IVA verificada.
4. Revisar los registros de entrada antes de cualquier uso profesional posterior.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
