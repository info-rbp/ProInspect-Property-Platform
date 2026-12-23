# Security

This repository is currently public. Never commit real secrets, personal information, business-confidential data, private keys, database dumps, identity realm exports containing credentials, production logs or customer documents.

Report vulnerabilities privately to the repository owner through a private channel; do not post exploitable details in public issues. If a credential is exposed, revoke and rotate it immediately; deleting a file or making the repository private is insufficient.

The sole remote environment is for development. Use synthetic data only. Before enabling business functionality, verify secret handling, authentication, record-level authorisation, backups, restoration, logging redaction, dependency review and access controls. The local preview is deliberately unauthenticated and binds only to loopback.

Keep secret scanning/push protection where available and least-privilege access. Direct commits to main are authorised; CI remains an automated validation and deployment gate.

Phase 1 candidate security controls, private local paths and known gaps are documented in [docs/operations/SECURITY_AND_SECRETS.md](docs/operations/SECURITY_AND_SECRETS.md). Those controls are statically/unit tested only; no production security review or vulnerability test has been performed.
