# ProInspect Frappe Infrastructure

## Purpose

This directory contains the version-controlled configuration
for building the shared ProInspect Frappe application image.

## Applications

- Frappe Framework: version-16
- ERPNext: version-16
- HRMS: version-16
- CRM: version-16
- Helpdesk: version-16
- Insights: version-3

## Build configuration

- Containerfile: Custom layered Frappe image
- apps.json: Application manifest
- frappe-docker-revision.txt: Upstream Docker revision
- patches/: Downstream compatibility corrections

## Remote build

GitHub Actions performs the production-style image compilation
using a native ARM64 Linux runner.

The initial workflow is manually triggered.

Workflow:

.github/workflows/build-frappe.yml

## Container registry

ghcr.io/info-rbp/proinspect-frappe

Development tag:

16-dev

Commit-specific tag:

sha-<git-commit>

## Security

Do not commit environment files, database passwords,
Cloudflare credentials, customer information or backups.

## Local development

Pull the verified image from GHCR and retag it as:

proinspect/frappe:16-dev

Use the existing shared ProInspect runtime infrastructure.

## Compatibility

The initial build includes a Helpdesk import correction.
Remove this patch only after upstream compatibility has
been verified.

## Version management

The Frappe Docker repository revision is pinned.

Application branches currently remain moving references.
Exact application release locking is required before
production deployment.
