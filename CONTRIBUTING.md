# Contributing to OpenProcedures España

Thank you for helping keep this Spain reference repository accurate, local-first, and safe for professional review.

## What this repository accepts

- Corrections to documentation that describe the scaffold as it actually behaves.
- Synthetic or anonymized procedure cases under `tests/cases/` or a procedure `examples/` folder.
- Airlock pattern fixes that improve detection without sending data off the machine.
- Tests that strengthen draft-only, isolation, audit, or schema checks.
- Reports of AEAT or other administrative criterion changes, with a public source cited for later verification.

## What this repository does not accept

- Real client data, real NIF/NIE/CIF values, IBANs, payrolls, or invoices.
- The local salt, vault keys, or workspace client directories.
- Tax rates, thresholds, deadlines, BOE identifiers, or normative versions presented as verified unless a maintainer has recorded that verification.
- Code or docs that submit filings or call a public administration.
- Weakened tests or CI checks.
- Empty documentation pages.

## How to propose a procedure case

1. Use synthetic identifiers only.
2. Describe the intended edge in plain language.
3. Include the anonymized input JSON.
4. If an expected output is not yet known, say so. Do not invent a calculation result.
5. Open a pull request or an issue. No programming experience is required for a written case report.

## Review expectations

- Maintainers review safety first: draft-only, airlock, isolation, salt handling, and audit fields.
- Procedure changes stay marked `scaffold` or `placeholder` until verified rules exist.
- Documentation must stay consistent with `manifest.json` and the license files.
- A review is required before merge.

## Development

```bash
python3 -m pip install -r requirements.txt
python3 -m pytest
```

Follow `AGENTS.md` while working in this repository.

## License of contributions

By submitting a contribution you agree that it may be distributed under the repository dual license, MIT AND Apache-2.0. You may choose either license as a recipient; contributions are accepted so that recipients keep that choice.
