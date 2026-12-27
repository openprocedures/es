# Airlock local (España)

El airlock es el filtro local que debe ejecutarse antes de cualquier otro tratamiento de datos de clientes.

## Qué hace

`sanitizer.py` carga `patterns_es.yaml` y sustituye NIF, NIE, CIF, IBAN español, correos, teléfonos y líneas de dirección configuradas por tokens referenciales. La sustitución es determinista para la misma entrada y la misma sal.

El airlock no realiza llamadas de red. No envía datos a un modelo externo ni a una administración.

## Sal local

La sal no se incluye en el repositorio. Cárguela de una de estas fuentes:

1. Variable de entorno `OPENPROCEDURES_LOCAL_SALT`
2. Keyring del sistema
3. Fichero `~/.openprocedures/salt` con modo 600
4. Fichero legado `workspace/.local_salt` (ignorado por git)

La demo usa una sal sintética fija. Conservar la misma sal entre trimestres permite agregar el Modelo 347 por hash de contraparte.

La sal debe tener al menos 16 caracteres. No la registre en registros, borradores, auditoría ni contexto de un modelo.

El directorio de cada cliente se nombra `sha256(identificador_normalizado + sal_local)`. NIE y CIF usan el mismo esquema cuando identifican al cliente.

## Política de retención

`vault_policy.json` describe las reglas locales de retención y de claves de desanonimización. Es un borrador técnico. No contiene una sal real.

## Aislamiento

`workspace.py` confina lecturas y escrituras al directorio del cliente activo. Rechaza escapes con `..` y escapes por enlace simbólico.

## Auditoría

`audit.py` construye el bloque de trazabilidad y añade eventos a `audit_log.jsonl` sin identificadores en claro ni sal.
