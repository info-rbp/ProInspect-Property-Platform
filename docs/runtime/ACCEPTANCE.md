# Phase 1.3 runtime acceptance
Owner selected an existing local computer, 2026-12-22. No external VPS purchased.
| Stage | Current evidence | Remaining local acceptance |
| --- | --- | --- |
| 1.3.1 | Local-computer hosting selected; preflight and OS instructions prepared | Install Docker prerequisites, confirm capacity, local access, updates and firewall |
| 1.3.2 | Compose networks, restart/health settings and persistent volumes authored | Start and verify actual local containers |
| 1.3.3 | Candidate MariaDB, PG, Redis services and separate PG roles authored | Approve app compatibility, pin resolved images, verify local DB access/persistence |
| 1.3.4 | Dedicated remote-managed tunnel created with three ingress rules | Retrieve token locally, connect, validate origins, then change test hostnames |
| 1.3.5 | GitHub runtime CI, local bootstrap and explicit fast-forward deploy scripts authored | Validate CI and reviewed local update |
| 1.3.6 | Existing private R2 backup destination; local logical dump, D1 export, encrypted restic and document-copy scripts authored | Configure local credentials, run backup, verify encrypted copy, SQL/native restore, install schedule |
| 1.3.7 | Container health checks, loopback monitoring, disk/resource checks and scheduler examples authored | Verify local monitoring, configure schedule/alerts and actual failure detection |
| 1.3.8 | Acceptance instructions authored | Verify actual local evidence and approve progression |
No host-specific tests or actual service installations may be marked complete from repository configuration alone. Hosted CI is a disposable compatibility test, not evidence that the owner's machine is operating. Phase 1.2 accepted for progression by owner, remaining recovery and independent HTTPS validation deferred. First Git-triggered Cloudflare deployment succeeded; temporary force option removed.
