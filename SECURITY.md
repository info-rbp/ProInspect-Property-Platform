# Security

This repository is currently public. Never commit real secrets, personal information, business-confidential data, private keys, database dumps, identity realm exports containing credentials, production logs or customer documents.

Report vulnerabilities privately to the repository owner through a private channel; do not post exploitable details in public issues. If a credential is exposed, revoke and rotate it immediately; deleting a file or making the repository private is insufficient.

Production deployment is prohibited until environment isolation, secret handling, authentication, record-level authorisation, backups, restoration, logging redaction, dependency review and access controls have been verified. The local preview is deliberately unauthenticated and binds only to loopback.

GitHub settings to configure separately: protected main branch, required review and checks, blocked force-pushes, secret scanning/push protection where available, and least-privilege access.
