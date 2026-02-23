# Data Integrity — ALCOA+ Principles

**JTBD References**: JTBD-09-02 (indelible records), JTBD-12-04 (data validation), JTBD-13-01 (computerised system controls)

## Overview

Data integrity is the foundation of ISO 17025 compliance. Every design decision in the LIMS logging and audit subsystem traces back to the ALCOA+ principles. This document defines each principle and the concrete mechanisms the system uses to enforce it.

## ALCOA+ Principles

### Attributable

Every record is linked to the person or system process that created or modified it.

- **User actions**: `user_id`, `timestamp`, and `actor_role` captured automatically from the authenticated session
- **System actions**: attributed to a named system process (e.g. `system:scheduler`, `system:import`) with a process identifier
- **No anonymous writes**: the application rejects any data mutation without an authenticated actor
- **Role at time of action**: the actor's role is snapshotted at event time, not looked up retroactively

### Legible

All records are stored in human-readable formats.

- Compliance data uses open text formats: JSON, CSV, Markdown, PDF/A
- No proprietary binary formats for any record subject to regulatory review
- Audit trail events render to readable tables in the UI and exportable reports
- Log messages use plain language; codes are accompanied by human-readable descriptions

### Contemporaneous

Records are created at the time of the activity, not retrospectively.

- **Server-generated timestamps**: all `timestamp` fields use the application server's clock (synced via NTP)
- **Client timestamps rejected**: the API does not accept client-provided timestamps for compliance records
- **Backdating prevention**: any attempt to submit a record with a past timestamp is rejected and logged as a WARNING
- **Clock monitoring**: NTP drift > 1 second triggers an alert; > 5 seconds halts audit writes until resolved

### Original

The original record is always preserved; amendments create new versions.

- **Version history**: every compliance record maintains a version chain — v1 (original), v2 (amendment), etc.
- **No in-place updates**: changes produce a new version; the previous version remains in the database unmodified
- **Audit linkage**: each version links to the audit event that created it via `correlation_id`
- **UI display**: original and current values shown side-by-side when viewing amended records

### Accurate

Data accuracy is enforced through validation at every entry point.

- **Input validation**: type checks, range checks, required field enforcement at API and UI layers
- **Unit verification**: measurement units validated against method-defined acceptable units
- **Calculation verification**: automated calculations tested against known reference values during validation
- **Rounding rules**: defined per method, applied consistently, documented in method configuration
- **Cross-checks**: where applicable, results cross-checked against expected ranges or duplicate measurements

### Complete (ALCOA+)

No selective deletion; all data pertaining to an activity is captured.

- **Soft delete only**: records are marked as deleted (`is_deleted = true`, `deleted_by`, `deleted_at`) but never physically removed during the retention period
- **Mandatory fields**: all fields required for compliance are enforced as NOT NULL at the database level
- **Sequence gaps**: the system detects and flags gaps in expected sequences (e.g. missing sample numbers)
- **Metadata captured**: supporting metadata (instrument ID, method version, environmental conditions) recorded alongside primary results

### Consistent (ALCOA+)

Uniform formats and terminology across the entire system.

- **Date/time**: ISO 8601 UTC everywhere — `YYYY-MM-DDTHH:MM:SS.sssZ`
- **Units**: SI units as default; non-SI units permitted only where method-specified, with conversion factors stored
- **Terminology**: controlled vocabulary for event types, resource types, and status values
- **Identifiers**: consistent format per entity type (e.g. `S-YYYY-NNNNN` for samples, `EQ-NNNN` for equipment)

### Enduring (ALCOA+)

Records remain intact and retrievable for the full retention period.

- **Durable storage**: database with WAL (Write-Ahead Logging), replicated storage
- **Backup**: automated daily backups with integrity verification (see Backup and Recovery below)
- **Retention enforcement**: records cannot be deleted before their retention period expires
- **Migration plans**: documented procedures for migrating data when storage formats or systems change

### Available (ALCOA+)

Authorised personnel can access any record within defined retrieval times.

- **Active records**: immediate access (< 2 seconds) from online database
- **Archived records**: retrievable within 48 hours from cold storage
- **Access control**: role-based access ensures only authorised users can view specific record types
- **Search**: full-text and structured search across all record types

## Electronic Record Controls (§7.8.1.2)

Per ISO 17025 §7.8.1.2, the system implements:

| Control | Implementation |
|---|---|
| **Password protection** | Bcrypt-hashed passwords, minimum complexity requirements, 90-day rotation |
| **Access control** | Role-based permissions, principle of least privilege, quarterly access reviews |
| **Backup procedures** | Daily incremental, weekly full, encrypted, stored off-site |
| **Program controls** | Version-controlled source code, change management process, validated deployments |

## Electronic Signatures

For report authorisation and other signing events:

- Electronic signatures are legally equivalent to handwritten signatures within the LIMS
- Each signature captures: `signer_id`, `signer_role`, `timestamp`, `signature_meaning` (e.g. "approved", "reviewed")
- Signatures are bound to the specific version of the document being signed
- Signature verification available on-demand and included in compliance reports
- Signers authenticate at the time of signing (re-authentication required)

## Backup and Recovery

| Metric | Target |
|---|---|
| **RPO** (Recovery Point Objective) | 1 hour — maximum 1 hour of data loss in disaster scenario |
| **RTO** (Recovery Time Objective) | 4 hours — system restored to operational state within 4 hours |
| **Backup frequency** | Incremental every hour, full backup daily |
| **Backup verification** | Automated restore test monthly, manual verification quarterly |
| **Off-site copies** | Encrypted backups replicated to geographically separate location |

## Data Migration

When migrating data between system versions:

1. **Pre-migration audit**: full integrity check of source data, record counts, hash verification
2. **Migration script**: version-controlled, tested against copy of production data
3. **Parallel operation**: old and new systems run in parallel during validation period
4. **Post-migration verification**: record counts match, hash verification of migrated records, spot-check of 5% of records
5. **Rollback plan**: documented procedure to revert to previous system if migration fails
6. **Migration log**: all migration actions logged in the audit trail with `event_type: data_migration`
