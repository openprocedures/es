# SKILL.md — es.aeat.303

Carga solo esta carpeta y el contrato raíz del repositorio.

1. Obedece `AGENTS.md`: Draft-Only primero, airlock primero, aislamiento de clientes y rastro de auditoría.
2. Lee `rules.yaml`. El estado es `scaffold` y `rules_verified` es falso. Detén los cálculos.
3. Sanitiza la entrada con `airlock/sanitizer.py`.
4. Valida la entrada anonimizada contra `input.schema.json`.
5. Monta un borrador local. No inventes tipos, umbrales, plazos ni identificadores BOE.
6. Valida la salida contra `output.schema.json`, incluido el bloque de auditoría.
7. Escribe el borrador solo bajo el directorio del cliente activo y añade `audit_log.jsonl`.
8. Muestra la lista de revisión humana y detente.

Este procedimiento no puede presentar un trámite.
