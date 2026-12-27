# SKILL.md — es.aeat.036

Load only this folder plus the repository root contract.

1. Obey `AGENTS.md`: Draft-Only first, airlock first, client isolation, audit trail.
2. Read `rules.yaml`. Status is `scaffold` and `rules_verified` is false. Halt calculations.
3. Sanitize input with `airlock/sanitizer.py`.
4. Validate the anonymized input against `input.schema.json`.
5. Assemble a local draft. Do not invent rates, thresholds, deadlines, or BOE identifiers.
6. Validate the output against `output.schema.json`, including the audit block.
7. Write the draft only under the active client directory and append `audit_log.jsonl`.
8. Show the human-review checklist and stop.

This procedure cannot submit a filing.
