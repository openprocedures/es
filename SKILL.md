# SKILL.md — OpenProcedures España root protocol

## Purpose

Use this repository as a local, draft-only workspace for Spanish administrative procedures. The current tree is a scaffold: it sanitizes data, isolates clients, validates schemas, and writes unverified drafts with an audit trail. It does not calculate verified tax, labour, corporate, or homeowners' association results.

## Load order

1. Read `AGENTS.md` and obey Draft-Only as the first directive.
2. Read `manifest.json`. Confirm `execution_mode` is `DRAFT_ONLY`, `airlock_required` is `true`, and `pii_retention` is `ZERO`.
3. Read this file.
4. Load only the target procedure folder under `procedures/`.

## Local salt

Load the salt from `OPENPROCEDURES_LOCAL_SALT` or `workspace/.local_salt`. Abort if the salt is missing or shorter than 16 characters. Never print, log, commit, or place the salt in model context.

## Airlock

Pass every invoice, ledger, payroll, export, and free-text payload through `airlock/sanitizer.py` before any other processing. The airlock is local and must not use the network.

## Client workspace

Derive the client directory as `sha256(normalized_identifier + local_salt)`. Confine every read and write to `workspace/clients/<hash>/`. Reject `..` and symlink escapes.

## Normative check

If `manifest.json` normative fields are `null` or unverified, or the procedure status is `scaffold` or `placeholder`, halt calculations and emit the structured warning from `airlock/normative.py`. Scaffold assembly may continue only as an explicitly unverified local draft.

## Procedure run

For a scaffold AEAT procedure (`es.aeat.036`, `303`, `130`, `111`, `115`, `347`, `349`):

1. Sanitize the input.
2. Validate against `input.schema.json`.
3. Assemble a local draft. Do not invent rates, thresholds, or deadlines.
4. Attach the audit block required by `output.schema.json`.
5. Append `audit_log.jsonl`.
6. Present the human-review checklist and stop.

Placeholder procedures (`TicketBAI`, `SILTRA`, `Modelo 200`, `LPH/CCCat`) return `PLACEHOLDER_NOT_IMPLEMENTED`.

## HTTP 422 / 402 boundary

Local tools in this repository do not perform HTTP 402 calls. If a task requires a remote x402 / MPP service listed in `manifest.json`, the protocol requires an HTTP 422 preflight first. This repository does not implement those remote services. Do not call them from airlock or procedure code.

## Forbidden actions

Do not submit filings, sign with a digital certificate, or call AEAT, TGSS, the Commercial Registry, or any other administration.
