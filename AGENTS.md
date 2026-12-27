# AGENTS.md — OpenProcedures España

## 1. First directive: Draft-Only

All operations in this repository are limited to reading, validating, and generating local drafts, import files, and supporting reports for human review.

This repository has no technical capability to submit tax returns, census filings, labour filings, or any other irreversible action to AEAT, TGSS, the Commercial Registry, DEHú, or any other public administration. Electronic filing, digital-certificate use, and official presentation remain exclusively with the licensed human professional.

If a requested action would submit, sign, pay, notify, or otherwise change an official record, halt and return a structured refusal. Do not invent a submission path.

## 2. Airlock first

Never read raw client files from the firm filesystem into model context.

All ingestion of invoices, ledgers, payrolls, ERP exports, and free text must pass through the local airlock (`airlock/sanitizer.py`, patterns in `airlock/patterns_es.yaml`) before any content can reach a language model or leave the machine.

- The airlock runs locally and performs no network access.
- Tax identifiers (NIF, NIE, CIF), Spanish IBANs, emails, phones, and other configured personal-data patterns are replaced with referential tokens.
- The local salt is never committed, never logged, and never placed in drafts, audit records, or model context.

## 3. Client isolation

Client workspaces live only at `workspace/clients/<sha256_nif>/`, where the directory name is `sha256(normalized_identifier + local_salt)`. NIE and CIF follow the same scheme when they identify the client.

- The only writable client area is the active client's directory.
- Refuse reads and writes that escape that directory, including `..` segments and symlink escapes.
- Do not open another client's workspace during the same session.
- `workspace/` client data is local and git-ignored.

## 4. Normative freshness

Before any procedure work, read `manifest.json` and the procedure `rules.yaml`.

Halt and emit a structured warning when any of the following is true:

- `normative_status.last_verified_boe_id`, `normative_version`, `effective_from`, or `effective_to` is `null` or marked unverified.
- The transaction date falls outside a verified validity window.
- The procedure `status` is `scaffold` or `placeholder`.
- `rules.yaml` declares that rules are not verified.
- `liability_backed` is `false` and the caller asked for insured or binding output.

Do not invent tax rates, thresholds, deadlines, BOE identifiers, or normative versions. Do not treat scaffold schemas as verified calculation engines.

## 5. Mandatory audit trail

A procedure run is incomplete unless the output contains the traceability block required by `output.schema.json`:

- `input_hash` — SHA-256 of the anonymized input
- `rules_version`
- `output_hash`
- `verification_timestamp`
- `human_review_checklist` — 3 to 5 points the advisor must review before approving the draft

Append the same event to `workspace/clients/<sha256_nif>/audit_log.jsonl`. Audit records must not contain raw identifiers or the local salt.

## 6. Local OSS versus HTTP 402

Local open-source work in this repository is unauthenticated, draft-only, and runs on the firm's machine: airlock sanitization, schema validation, workspace isolation, audit trails, and scaffold draft assembly.

Any HTTP 402 / x402 / MPP call is outside local execution. Before such a call, the protocol requires an HTTP 422 preflight that simulates cost, scope, and requirements so a human or budget policy can approve or refuse it. This repository does not implement those remote services and must not call them from airlock or procedure code.

If a task needs live DEHú access, PSD2 aggregation, binding doctrinal research, an insured oracle, or a human-node handoff, stop locally, prepare a dossier, and report that the step is outside this repository's draft-only local boundary.

## 7. Execution protocol

1. Load this file, `SKILL.md`, `manifest.json`, and the target procedure folder only.
2. Confirm `execution_mode` is `DRAFT_ONLY` and `airlock_required` is `true`.
3. Load the local salt from the environment or the git-ignored salt file. Abort if it is missing.
4. Sanitize every client payload with the airlock.
5. Resolve the client workspace from the sanitized or locally hashed identifier and confine all paths to that directory.
6. Check normative freshness. If unverified, halt calculations and continue only with an explicitly unverified scaffold draft when the caller requested scaffold assembly.
7. Validate input against `input.schema.json`.
8. Produce a local draft that conforms to `output.schema.json`, including the audit block.
9. Append the audit event. Present the human-review checklist. Stop.

## 8. What agents must not do

- Submit filings or call administration APIs.
- Bypass the airlock.
- Write outside the active client directory.
- Log or commit the salt or raw NIF/NIE/CIF values.
- Mark unverified rules as verified.
- Treat later-phase placeholders (TicketBAI, SILTRA, Modelo 200, LPH/CCCat) as implemented.
- Weaken tests or CI checks to obtain a passing run.
- Share real client data, salts, or credentials in issues, pull requests, discussions, or logs.
