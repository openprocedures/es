# Security policy

## Scope

This policy covers the OpenProcedures España repository: the local airlock, client isolation, audit trail, draft-only pipeline, documentation, and CI.

## Reporting a vulnerability

Report security issues privately. Do not open a public issue that includes exploit details, real client data, salts, or credentials.

Preferred channel: use GitHub private vulnerability reporting for `openprocedures/es` if it is enabled. If it is not available, contact the repository maintainers through a private GitHub message and include:

- A description of the issue
- The affected files or flow
- Synthetic reproduction steps
- The impact on draft-only mode, airlock, isolation, salt handling, or audit logs

Do not send real NIF, NIE, CIF, IBAN, payroll, or invoice data.

## Expected safe behavior

- No tool submits filings or calls a public administration.
- The airlock runs locally and performs no network access.
- Client paths cannot escape `workspace/clients/<hash>/`.
- The local salt is never committed or written to audit logs.
- Audit records omit raw identifiers.

## Out of scope for public reports

- Requests to add filing submission
- Requests to commit a real salt or real client workspace
- Findings that depend only on missing verified tax rules in this scaffold, unless they also break a safety control

## After a report

Maintainers acknowledge the report, reproduce it with synthetic data, and fix the safety control. Tests are added or strengthened. Checks are not weakened to hide a failure.
