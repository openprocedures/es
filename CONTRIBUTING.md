# Contributing to OpenProcedures España

This is a public open-source project. Contributions are welcome when they keep the Spain reference repository accurate, local-first, and safe for professional review.

## How to contribute

1. Read `AGENTS.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, and this file.
2. Open or comment on an issue using the GitHub issue forms. Do not paste real client data.
3. Fork `openprocedures/es`.
4. Create a branch on your fork.
5. Make the change, add or strengthen tests, and run `python3 -m pytest`.
6. Open a pull request against `main` on `openprocedures/es`.
7. Wait for the required `scaffold` CI check and a maintainer review.

Direct pushes to `main` are not the contribution path. Use a fork and a pull request.

## What this repository accepts

- Corrections to documentation that describe the scaffold as it actually behaves.
- Synthetic or anonymized procedure cases under `tests/cases/` or a procedure `examples/` folder.
- Airlock pattern fixes that improve detection without sending data off the machine.
- Tests that strengthen draft-only, isolation, audit, or schema checks.
- Reports of AEAT or other administrative criterion changes, with a public source cited for later verification.

## What this repository does not accept

- Real client data, real NIF/NIE/CIF values, IBANs, payrolls, invoices, or any other personal or tax data.
- The local salt, vault keys, or workspace client directories.
- Tax rates, thresholds, deadlines, BOE identifiers, or normative versions presented as verified unless a maintainer has recorded that verification.
- Code or docs that submit filings or call a public administration.
- Weakened tests or CI checks.
- Empty documentation pages.

Sharing real client data in an issue, pull request, discussion, commit, or Actions log is prohibited. Maintainers will remove the content and may restrict the account.

## How to propose a procedure case

1. Use synthetic identifiers only.
2. Describe the intended edge in plain language.
3. Include the anonymized input JSON.
4. If an expected output is not yet known, say so. Do not invent a calculation result.
5. Use the procedure-case issue form or a pull request. No programming experience is required for a written case report.

## AI-assisted contributions

You may use an AI coding assistant. You remain responsible for the contribution.

- Review every generated file before you open the pull request.
- Do not paste real client data, salts, or credentials into an assistant.
- Follow `AGENTS.md`: draft-only, airlock first, client isolation, and audit trails.
- Say in the pull request if an assistant wrote a substantial part of the change.
- Do not submit unverified legal or tax rules as if they were checked.

## Review and merge

- Maintainers review safety first: draft-only, airlock, isolation, salt handling, and audit fields.
- Procedure changes stay marked `scaffold` or `placeholder` until verified rules exist.
- Documentation must stay consistent with `manifest.json` and the license files.
- The required CI check named `scaffold` must pass.
- Review conversations must be resolved.
- A maintainer review is required before merge.
- See `GOVERNANCE.md` for decision-making, roles, releases, and branch protection.

## Development

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest
```

Follow `AGENTS.md` while working in this repository.

## License of contributions

By submitting a contribution you agree that it may be distributed under the repository dual license, MIT AND Apache-2.0. You may choose either license as a recipient; contributions are accepted so that recipients keep that choice.
