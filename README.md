# OpenProcedures Spain — local Draft-Only tax preparation for service autónomos

[![CI](https://github.com/openprocedures/es/actions/workflows/ci.yml/badge.svg)](https://github.com/openprocedures/es/actions/workflows/ci.yml)

OpenProcedures Spain is the country reference implementation for Spanish service freelancers in the common VAT territory. Version **0.1.0** is a Phase 1 local engine: it anonymizes inputs, isolates client workspaces, and produces auditable draft returns for human review. It does **not** file anything with the AEAT or any other authority.

Spanish landing page: [README.es.md](README.es.md)

## Guarantees

- **Local-first.** Client data stays on the firm machine. The airlock replaces tax IDs, IBANs, emails, phones, and configured addresses with tokens.
- **Draft-Only.** Every artifact is stamped `draft_only: true` and `DRAFT — PENDING HUMAN REVIEW`. Filing, digital certificates, and Cl@ve stay outside this repository.
- **Deterministic math.** Amounts use `decimal.Decimal` and half-up rounding to two decimals. Currency never uses binary floats.
- **Dual license.** MIT AND Apache-2.0. See [`LICENSE`](LICENSE), [`LICENSE-MIT`](LICENSE-MIT), and [`LICENSE-APACHE`](LICENSE-APACHE). Trademarks: [`TRADEMARK.md`](TRADEMARK.md).

## Phase 1 scope

In scope: natural-person service autónomos, simplified direct estimation, general VAT, no employees.

Out of scope (hard `OUT_OF_SCOPE` rejection): Canary Islands IGIC, Basque TicketBAI, Navarre, módulos, VAT prorrata, recargo de equivalencia, companies/SL, OSS/IOSS, payroll, Modelo 200, and annual returns.

## 60-second demo

```bash
python3 -m pip install -r requirements.txt
python3 -m openprocedures_es demo
```

The demo needs no environment variables. It uses synthetic data and writes draft books, box summaries, and `audit_record.json` under `workspace/clients/client_demo/`.

Installable entry point:

```bash
python3 -m pip install .
openprocedures-es demo
```

## Human review

Read [`DISCLAIMER.md`](DISCLAIMER.md) and [`VERIFICATION.md`](VERIFICATION.md). Some rules are cited and tested; others remain `unverified`. Do not treat a draft as a filed return.

## CI

The required check name remains `scaffold`. The workflow runs Ruff, mypy, schema validation, and pytest. See [`.github/workflows/ci.yml`](.github/workflows/ci.yml).

## Language

English is the primary language of OpenProcedures. This repository is in Spanish, except this `README.md`. There is no Catalan documentation.
