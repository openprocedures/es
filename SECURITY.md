# Security policy

## Scope

This policy covers the public OpenProcedures España repository: the local airlock, client isolation, audit trail, draft-only pipeline, documentation, CI, and the GitHub security settings applied to the repository.

## Reporting a vulnerability

Report security issues privately. Do not open a public issue, discussion, or pull request that includes exploit details, real client data, salts, or credentials.

Preferred channel: GitHub private vulnerability reporting for `openprocedures/es` is enabled. Use [Report a vulnerability](https://github.com/openprocedures/es/security/advisories/new).

Include:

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
- Pull requests from forks run with least-privilege workflow permissions and do not use `pull_request_target` to execute untrusted code.

## Repository security settings

The following are enabled on this public repository: secret scanning, secret scanning push protection, Dependabot alerts and security updates, private vulnerability reporting, and Discussions. Workflow tokens default to read-only. First-time external contributors' workflow runs require approval.

`main` requires pull requests, passing CI, and resolved conversations. Those rules apply to administrators. Force pushes and deletion of `main` are blocked.

This file documents those settings. It does not change them.

## Out of scope for public reports

- Requests to add filing submission
- Requests to commit a real salt or real client workspace
- Findings that depend only on missing verified tax rules in this scaffold, unless they also break a safety control

## After a report

Maintainers acknowledge the report, reproduce it with synthetic data, and fix the safety control. Tests are added or strengthened. Checks are not weakened to hide a failure.
