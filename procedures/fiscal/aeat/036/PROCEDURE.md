# Modelo 036 — declaración censal

**Estado:** scaffold. Las reglas no están verificadas. Este procedimiento no calcula resultados fiscales.

## Propósito

Preparar un borrador de trabajo para altas, modificaciones o bajas censales. El andamiaje no envía la declaración ni aplica reglas censales verificadas.

## Entradas

Identificador del cliente ya tratado por el airlock, periodo o fecha de trabajo, y notas o registros sintéticos que el profesional quiera ordenar.

Toda entrada con datos de clientes debe pasar primero por el airlock local. Los ejemplos de esta carpeta usan solo datos sintéticos.

## Salidas

Un borrador local marcado como scaffold, sin cálculo verificado, con bloque de auditoría y lista de revisión humana.

La salida permanece en `workspace/clients/<hash>/drafts/`. No se presenta ante la AEAT ni ante ninguna otra administración.

## Límite Draft-Only

Esta carpeta no contiene ninguna vía de presentación, firma o envío telemático. El profesional revisa el borrador y decide, fuera de esta herramienta, cualquier paso oficial.

## Lista de revisión humana

1. Confirmar que el cliente y el tipo de movimiento censal descritos son los correctos.
2. Comprobar que no quedan NIF, NIE, CIF o IBAN en claro en el borrador.
3. Leer el aviso de normativa no verificada y no usar el borrador como declaración presentada.
4. Revisar que la lista de revisión humana está completa antes de cualquier paso oficial fuera de esta herramienta.

## Normativa

`rules.yaml` declara `rules_verified: false`. No hay tipos, umbrales, plazos ni identificadores BOE verificados en esta carpeta.
