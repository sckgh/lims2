# Logging & Audit Trail Architecture

## Overview

This subsystem serves a dual purpose:

1. **Operational Logging** — errors, warnings, system events for development and operations teams using the Python `logging` module with structured JSON output.
2. **Regulatory Compliance Audit Trail** — an immutable, append-only record with cryptographic integrity that satisfies ISO 17025 and NATA requirements for indelible records.

Both streams share a common `correlation_id` so that any operational event can be traced to its corresponding audit record and vice versa.

## Governing Principles

All record-keeping follows **ALCOA+**:

| Principle | Meaning |
|---|---|
| **A**ttributable | Every record linked to the person or system that created it |
| **L**egible | Human-readable, no proprietary binary formats for compliance data |
| **C**ontemporaneous | Created at the time of the activity, server-timestamped |
| **O**riginal | Original record always preserved; amendments create new versions |
| **A**ccurate | Input validation, range checks, verified calculations |
| **+C**omplete | No selective deletion; soft-delete only |
| **+C**onsistent | ISO 8601 dates, SI units, consistent terminology |
| **+E**nduring | Durable storage, backed up, retrievable for full retention period |
| **+A**vailable | Authorised personnel can access any record within defined SLA |

## Architecture

```
┌─────────────────────┐
│   LIMS Application  │
└──────┬────────┬─────┘
       │        │
       ▼        ▼
┌──────────┐  ┌──────────────────┐
│Operational│  │ Audit Trail      │
│  Logger   │  │   Writer         │
└─────┬─────┘  └────────┬─────────┘
      │                 │
      ▼                 ▼
┌──────────┐  ┌──────────────────┐
│   Log    │  │ Immutable Audit  │
│Aggregator│  │     Store        │
└─────┬─────┘  └────────┬─────────┘
      │                 │
      ▼                 ▼
┌──────────┐  ┌──────────────────┐
│Monitoring│  │   Compliance     │
│ & Alerts │  │    Reports       │
└──────────┘  └──────────────────┘
```

## Log Destinations

| Destination | Purpose | Retention |
|---|---|---|
| **Rotated log files** | Operational diagnostics | 90 days |
| **Database (audit table)** | Immutable audit trail | Matches governed record retention |
| **External SIEM** | Security/forensic analysis (optional) | Per SIEM policy |

## Correlation

Every user or system action generates a `correlation_id` (UUID v4). This identifier appears in both the operational log entry and the corresponding audit event, enabling end-to-end traceability from a user click through to the compliance record.

## Document Index

| Document | Description |
|---|---|
| [Operational Logging](operational-logging.md) | Log levels, format, rotation, Python configuration, monitoring |
| [Audit Trail](audit-trail.md) | Immutable compliance audit trail schema, event types, tamper detection |
| [Data Integrity](data-integrity.md) | ALCOA+ enforcement, electronic records/signatures, backup & recovery |
| [Access Control Logging](access-control-log.md) | Facility access, system access, record access, device register |
| [Retention & Archival](retention-archival.md) | Retention schedule, archival tiers, disposal procedures |

## Cross-References

- **JTBD-09-02** — Indelible records: original observations preserved, amendments traceable
- **JTBD-15-01** — Security: access control, authentication, authorisation logging
- **JTBD-13-01** — Computerised system controls: validation, data integrity, electronic records
- **JTBD-13-04** — System monitoring and operational health
- **JTBD-14-01** — Record retention and archival requirements
