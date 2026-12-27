# SKILL.md — protocolo raíz de OpenProcedures España

## Propósito

Usa este repositorio como espacio de trabajo local y Draft-Only para procedimientos administrativos españoles. El árbol actual es un andamiaje: sanitiza datos, aísla clientes, valida esquemas y escribe borradores no verificados con rastro de auditoría. No calcula resultados verificados de impuestos, trabajo, sociedades ni comunidades de propietarios.

## Orden de carga

1. Lee `AGENTS.md` y obedece Draft-Only como primera directiva.
2. Lee `manifest.json`. Confirma que `execution_mode` es `DRAFT_ONLY`, que `airlock_required` es `true` y que `pii_retention` es `ZERO`.
3. Lee este fichero.
4. Carga solo la carpeta del procedimiento objetivo bajo `procedures/`.

## Sal local

Carga la sal desde `OPENPROCEDURES_LOCAL_SALT` o `workspace/.local_salt`. Aborta si falta o tiene menos de 16 caracteres. Nunca imprimas, registres, confirmes ni coloques la sal en el contexto de un modelo.

## Airlock

Pasa cada factura, libro, nómina, exportación y texto libre por `airlock/sanitizer.py` antes de cualquier otro proceso. El airlock es local y no debe usar la red.

## Espacio de trabajo del cliente

Deriva el directorio del cliente como `sha256(normalized_identifier + local_salt)`. Confina cada lectura y escritura a `workspace/clients/<hash>/`. Rechaza `..` y escapes por enlace simbólico.

## Comprobación normativa

Si los campos normativos de `manifest.json` son `null` o no verificados, o el estado del procedimiento es `scaffold` o `placeholder`, detén los cálculos y emite el aviso estructurado de `airlock/normative.py`. El montaje de andamiaje solo puede continuar como borrador local explícitamente no verificado.

## Ejecución de un procedimiento

Para un procedimiento AEAT de andamiaje (`es.aeat.036`, `303`, `130`, `111`, `115`, `347`, `349`):

1. Sanitiza la entrada.
2. Valida contra `input.schema.json`.
3. Monta un borrador local. No inventes tipos, umbrales ni plazos.
4. Adjunta el bloque de auditoría exigido por `output.schema.json`.
5. Añade `audit_log.jsonl`.
6. Presenta la lista de revisión humana y detente.

Los procedimientos marcador (`TicketBAI`, `SILTRA`, `Modelo 200`, `LPH/CCCat`) devuelven `PLACEHOLDER_NOT_IMPLEMENTED`.

## Límite HTTP 422 / 402

Las herramientas locales de este repositorio no realizan llamadas HTTP 402. Si una tarea requiere un servicio remoto x402 / MPP listado en `manifest.json`, el protocolo exige primero un preflight HTTP 422. Este repositorio no implementa esos servicios remotos. No los llames desde el airlock ni desde el código de procedimientos.

## Acciones prohibidas

No presentes trámites, no firmes con certificado digital y no llames a la AEAT, la TGSS, el Registro Mercantil ni ninguna otra administración.
