# Governance

This document describes technical maintainership, review, releases, and the GitHub protections already applied to `openprocedures/es`. It does not describe commercial programs.

## Purpose

The repository is the public Spain reference scaffold for OpenProcedures. Maintainers keep the layout, safety contract, documentation, and tests consistent with the country-repository architecture.

## Roles

- **Maintainers** triage issues, review pull requests, merge changes that meet the rules, keep CI meaningful, and decide when a procedure may leave `scaffold` or `placeholder` status. The current code owner is `@acrespillo`, as recorded in `.github/CODEOWNERS`.
- **Reviewers** check draft-only behavior, airlock coverage, client isolation, audit fields, license completeness, and the absence of invented verified rules.
- **Contributors** propose documentation, synthetic cases, code, and tests from a fork.

## Decision-making

- Technical changes land through pull requests to `main`.
- Safety regressions are rejected even if a feature appears convenient.
- Normative metadata stays `null` or explicitly unverified until a recorded verification exists.
- `liability_backed` remains `false` in this open repository.
- Placeholder procedures stay unimplemented until a later phase adds real, reviewed rules.
- Documentation and both full license texts must remain complete.
- If maintainers disagree, the change stays unmerged until the safety and accuracy questions are resolved in the pull request or a linked issue.
- Conduct issues follow `CODE_OF_CONDUCT.md`. Security issues follow `SECURITY.md`.

## Review and merge rules

1. Open or reference an issue that describes the technical change.
2. Submit a pull request from a fork or a branch.
3. The required CI check `scaffold` must pass.
4. Review conversations must be resolved.
5. A maintainer review is recorded before merge.
6. Do not merge failing checks by weakening them.
7. Do not force-push or delete `main`.

## Releases and versioning

This repository is still a scaffold. There is no published release yet.

When releases begin:

- Use annotated Git tags of the form `vMAJOR.MINOR.PATCH`.
- `MAJOR` changes when a documented contract breaks, such as `manifest.json`, schemas, or the draft-only safety contract.
- `MINOR` changes when a procedure, adapter, or documented capability is added without breaking that contract.
- `PATCH` changes for fixes that do not change the contract.
- A release note must state whether procedures remain `scaffold` or `placeholder`, and must not claim verified tax rules unless that verification is recorded.
- Tags are created from `main` after CI and review. Releases do not submit filings.

## Applied GitHub settings

These settings are already configured on the public repository. This pull request documents them and does not change repository settings.

Confirmed from repository metadata or the security API where the integration could read them:

- The repository is public.
- Discussions are enabled.
- Secret scanning is enabled.
- Secret scanning push protection is enabled.
- Dependabot security updates are enabled.
- Private vulnerability reporting is enabled.

Configured by the maintainer, as stated on issue #1 (the integration token cannot read branch-protection or Actions-permission APIs):

- `main` requires pull requests.
- `main` requires passing CI.
- `main` requires resolved conversations.
- Protection applies to administrators.
- Force pushes to `main` are blocked.
- Deletion of `main` is blocked.
- Dependabot alerts are enabled.
- Workflow tokens default to read-only.
- First-time external contributors' workflow runs require approval.

The required CI check name is `scaffold`. The workflow in `.github/workflows/ci.yml` runs that job on every pull request to `main`.

## Normative updates

`normative/boe_registry.json` starts unverified. `normative/scripts/check_boe_updates.py` does not contact official sources. A future verified update must record the source, the date, and the reviewer. Until then, agents halt calculations.

## Security reports

Follow `SECURITY.md`. Do not discuss undisclosed vulnerabilities in public issues.

## License

Repository materials are dual-licensed under MIT AND Apache-2.0, as stated in `LICENSE`.
