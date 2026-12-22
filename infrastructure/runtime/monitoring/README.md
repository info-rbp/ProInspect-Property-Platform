# Runtime monitoring
The base services have health checks, restart policies and bounded memory. Run `bash scripts/monitor.sh` for status, CPU/RAM and host disk usage; add `--tunnel` once the connector is running. Mailpit UI and tunnel readiness are loopback-only. Logs remain local. Docker Desktop must be running and the host awake; Cloudflare cannot keep an offline origin running.

Use the host scheduler (cron on Linux/WSL or an appropriate local scheduler on macOS/Windows) after verifying the commands manually. Example entries, substitute the absolute checkout path and PATH to Docker/restic/rclone:
```cron
*/5 * * * * /bin/bash /absolute/checkout/infrastructure/runtime/scripts/scheduled.sh monitor --tunnel
0 2 * * * /bin/bash /absolute/checkout/infrastructure/runtime/scripts/scheduled.sh backup --remote
```
Start with monitor without --tunnel until connected. Use backup --local until the encrypted R2 repository, D1 export token and document read-only remote are configured. Configure local scheduler failure email or a private alert destination; no external notification credential is assumed. Review log retention, backup growth and Docker VM disk usage. A successful status check is not an application-level smoke test. No local scheduler is installed remotely.
