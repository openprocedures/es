# Governance

This document describes technical maintainership and review for `openprocedures/es`. It does not describe commercial programs.

## Purpose

The repository is the Spain reference scaffold for OpenProcedures. Maintainers keep the layout, safety contract, documentation, and tests consistent with the country-repository architecture.

## Roles

- **Maintainers** merge changes, keep CI meaningful, and decide when a procedure may leave `scaffold` or `placeholder` status.
- **Reviewers** check draft-only behavior, airlock coverage, client isolation, audit fields, license completeness, and the absence of invented verified rules.
- **Contributors** propose documentation, synthetic cases, code, and tests.

## Decision rules

- Safety regressions are rejected even if a feature appears convenient.
- Normative metadata stays `null` or explicitly unverified until a recorded verification exists.
- `liability_backed` remains `false` in this open repository.
- Placeholder procedures stay unimplemented until a later phase adds real, reviewed rules.
- Documentation and both full license texts must remain complete.

## Change process

1. Open or reference an issue that describes the technical change.
2. Submit a pull request from a branch.
3. CI must pass: schemas, manifest flags, airlock, isolation, audit, documentation presence, and tests.
4. A maintainer review is recorded before merge.
5. Do not merge failing checks by weakening them.

## Normative updates

`normative/boe_registry.json` starts unverified. `normative/scripts/check_boe_updates.py` does not contact official sources. A future verified update must record the source, the date, and the reviewer. Until then, agents halt calculations.

## Security reports

Follow `SECURITY.md`. Do not discuss undisclosed vulnerabilities in public issues.

## License

Repository materials are dual-licensed under MIT AND Apache-2.0, as stated in `LICENSE`.
