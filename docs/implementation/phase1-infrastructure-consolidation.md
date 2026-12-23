# ProInspect Phase 1 Infrastructure Consolidation

## Objective

Consolidate the existing successful Frappe installation
into a reproducible, persistent, tested and
version-controlled infrastructure deployment.

Preserve the existing ProInspect development site
and all seven installed Frappe applications.

## Existing environment

Repository:
info-rbp/ProInspect-Property-Platform

Architecture:
Apple Silicon / linux-arm64

Development site:
test-frappe.proinspect.systems

Local frontend:
127.0.0.1:8081

Internal frontend port:
8080

Existing Frappe application project:
proinspect-frappe

Shared Docker network:
proinspect-runtime-frappe

Existing database:
MariaDB

Supporting database:
PostgreSQL

Existing services:
Redis cache
Redis queue
Mailpit

## Verified application versions

Frappe: 16.68.0
ERPNext: 16.64.0
HRMS: 16.61.0
CRM: 16.10.0
Helpdesk: 16.3.0
Insights: 3.52.2
Telephony: 0.0.1

## Verified image

ghcr.io/info-rbp/proinspect-frappe

Build commit:
b596cff7dc295b803d1ab4000aaed814d1344e05

Workflow run:
51263508606

Image digest:
sha256:5e043088f96e9d177ed5323053222db2b4213b5d84dc306d87cadc818999774c

## Existing compatibility corrections

1. Helpdesk email rendering import compatibility.
2. Mandatory Telephony dependency.
3. Helpdesk duplicate Tag.color custom field.
4. MariaDB character-set compatibility.
5. MariaDB snapshot isolation compatibility.

All existing corrections must be preserved.

## Confirmed Flow Server findings

The Flow executable exists at:

/home/frappe/frappe-bench/env/bin/flow

The daemon communicates through:

/home/frappe/frappe-bench/flow-server/flow.sock

Persistent Flow state is stored at:

/home/frappe/frappe-bench/sites/flow-server/

Site sessions and extensions are stored within:

sites/<site>/private/flow/

The site-specific Flow secret already exists.

The missing ps utility prevented the daemon lifecycle
from handling a stale process identifier.

Installing procps inside the backend temporarily
resolved the issue.

The Flow daemon subsequently started successfully.

Backend health endpoint returned:

{'ok': True}

The short queue, long queue and scheduler containers
could not access the Flow Unix socket.

Permanent cross-container integration is required.

## Required architecture

Use one central repository.

Use one shared Frappe site and authoritative
MariaDB transactional database.

Preserve existing Docker project names,
network names and persistent volume names.

Do not duplicate business data.

Do not introduce Keycloak or Documenso in this
work package.

Do not implement Phase 2 business functionality.

Do not migrate to Google Cloud.

