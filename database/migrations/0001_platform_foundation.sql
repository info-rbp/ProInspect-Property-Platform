-- Phase 1 technical platform schema for the dedicated Cloudflare D1 database.
-- No property, tenancy, financial or customer business entities are defined.
-- Apply only to the dedicated development database after backup checkpoint.

CREATE TABLE IF NOT EXISTS schema_migrations (
  version TEXT PRIMARY KEY,
  applied_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- A reference to a private R2 object owned by one authoritative application.
-- D1 stores metadata only; R2 stores bytes. Exactly one owner_system is recorded.
CREATE TABLE IF NOT EXISTS platform_object_references (
  id TEXT PRIMARY KEY,
  object_key TEXT NOT NULL UNIQUE,
  owner_system TEXT NOT NULL CHECK (owner_system IN ('core', 'frappe', 'documenso')),
  classification TEXT NOT NULL DEFAULT 'private' CHECK (classification IN ('private', 'confidential')),
  content_type TEXT NOT NULL,
  byte_size INTEGER NOT NULL CHECK (byte_size > 0),
  sha256 TEXT NOT NULL CHECK (length(sha256) = 64),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  created_by_ref TEXT NOT NULL,
  deleted_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_platform_object_references_owner
  ON platform_object_references (owner_system, created_at);

-- Append-only technical audit foundation. Metadata must be redacted before insert.
CREATE TABLE IF NOT EXISTS audit_events (
  id TEXT PRIMARY KEY,
  request_id TEXT NOT NULL,
  actor_ref TEXT NOT NULL,
  action TEXT NOT NULL,
  resource_type TEXT NOT NULL,
  resource_id TEXT,
  outcome TEXT NOT NULL CHECK (outcome IN ('allowed', 'denied', 'failed')),
  metadata_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

CREATE INDEX IF NOT EXISTS idx_audit_events_request
  ON audit_events (request_id);
CREATE INDEX IF NOT EXISTS idx_audit_events_created
  ON audit_events (created_at);

-- Server-side idempotency ledger for non-idempotent API requests.
CREATE TABLE IF NOT EXISTS idempotency_records (
  idempotency_key_hash TEXT PRIMARY KEY,
  request_fingerprint TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('in_progress', 'completed', 'failed')),
  response_status INTEGER,
  response_body TEXT,
  expires_at TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now'))
);

-- Technical feature flags default off until explicitly enabled by an authorised operator.
CREATE TABLE IF NOT EXISTS feature_flags (
  key TEXT PRIMARY KEY,
  enabled INTEGER NOT NULL DEFAULT 0 CHECK (enabled IN (0, 1)),
  updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ', 'now')),
  updated_by_ref TEXT NOT NULL
);

INSERT OR IGNORE INTO schema_migrations (version) VALUES ('0001_platform_foundation');
