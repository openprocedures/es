# Guía de buenas prácticas para el personal del despacho (borrador)

**Estado:** borrador de plantilla para uso interno. Pendiente de revisión por un profesional cualificado.  
**No es** un protocolo aprobado ni una instrucción jurídica verificada.

## Para qué sirve esta guía

Ayuda al personal administrativo a saber qué puede pasar por OpenProcedures España y qué debe bloquearse o detenerse.

## Qué puede hacer el personal con este andamiaje

- Trabajar en el ordenador del despacho, no en un servicio externo de OpenProcedures.
- Pasar facturas, libros, nóminas o exportaciones por el airlock local.
- Generar un borrador de trabajo para que lo revise la persona responsable.
- Guardar el borrador solo en la carpeta del cliente (`workspace/clients/<alias>/`).
- Anotar dudas para el profesional que firmará o presentará, si procede.

## Qué no puede hacer el personal

- Presentar un modelo, firmar con certificado digital o entrar en una sede electrónica usando esta herramienta. El repositorio no puede hacerlo.
- Copiar NIF, NIE, CIF, IBAN o nombres reales a un chat, un ticket o un ejemplo de prueba.
- Compartir la sal local (`OPENPROCEDURES_LOCAL_SALT` o `workspace/.local_salt`).
- Abrir la carpeta de un cliente mientras se trabaja con otro.
- Tratar un borrador como si fuera una liquidación verificada. Los procedimientos actuales están en estado `scaffold` y no calculan reglas fiscales verificadas.
- Usar TicketBAI, SILTRA, Modelo 200 o LPH/CCCat como si estuvieran implementados. Son marcadores de fase posterior.

## Qué bloquea o sustituye el airlock

El airlock busca patrones configurados y los cambia por tokens:

- NIF, NIE y CIF
- IBAN español
- Correos electrónicos
- Teléfonos españoles
- Líneas de dirección con prefijos habituales (Calle, Avenida, Plaza, y otros de `patterns_es.yaml`)

Si un documento trae datos personales con un formato no cubierto, el personal debe detenerse y avisar al responsable. No debe pegar el texto en un modelo externo.

## Qué debe revisar una persona antes de usar un borrador

1. Que el cliente y el periodo son los correctos.
2. Que no quedan identificadores en claro en el borrador.
3. Que el aviso de normativa no verificada está presente.
4. Que la lista de revisión humana está completa.
5. Que nadie ha intentado presentar el borrador desde esta herramienta.

## Incidentes

Si aparece un dato real en un sitio indebido, o se sospecha una fuga, se detiene el trabajo y se sigue `SECURITY.md`. No se publica el dato en una incidencia abierta.
