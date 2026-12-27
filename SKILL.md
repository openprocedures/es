# SKILL.md — protocolo raíz de OpenProcedures España

## Propósito

Usa este repositorio como espacio de trabajo local y Draft-Only. La Fase 1 calcula borradores deterministas para autónomos de servicios en territorio común. No presenta trámites.

## Orden de carga

1. Lee `AGENTS.md`.
2. Lee `manifest.json`, `scope-guardrails.yaml` y `rules/2026-2027/`.
3. Lee este fichero.
4. Carga solo la carpeta del procedimiento o el motor `openprocedures_es`.

## Sal local

En demo se usa una sal sintética fija. Fuera de demo: `OPENPROCEDURES_LOCAL_SALT` o el keyring del sistema. El fichero `~/.openprocedures/salt` con modo 600 solo se usa si el keyring no está disponible. Conserva la misma sal entre trimestres para el Modelo 347.

## Alias de cliente

Usa `--client client_001`. Rechaza NIF, NIE o CIF en la CLI.

## Airlock y aislamiento

Sanitiza antes de cualquier otro proceso. El directorio activo es `workspace/clients/<alias>/`. No leas el espacio de otro cliente.

## Ejecución

```bash
python3 -m openprocedures_es demo
python3 -m openprocedures_es onboard --answers data/synthetic/onboarding_answers.json
python3 -m openprocedures_es prepare --client client_001 --context data/synthetic/business_context.json --issued data/synthetic/emitidas.csv --received data/synthetic/recibidas_sin_duplicado.csv
python3 -m openprocedures_es prepare --client client_001 --context data/synthetic/business_context.json --issued data/synthetic/emitidas.csv --received data/synthetic/recibidas_sin_duplicado.csv --bank data/synthetic/banco.csv
python3 -m openprocedures_es validate-invoice --input data/synthetic/facturae_minima.xml
```

Si el alcance falla, devuelve `OUT_OF_SCOPE` y no emitas cifras.

## Guías

- `playbooks/`
- `rules/2026-2027/`
- `DISCLAIMER.md`

## Acciones prohibidas

No presentes trámites, no firmes y no llames a administraciones.
