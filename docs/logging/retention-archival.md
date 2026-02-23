# Record Retention & Archival

**JTBD References**: JTBD-14-01 (record retention), JTBD-09-03 (record storage), JTBD-13-04 (system monitoring)

## Overview

ISO 17025 §8.1.1 requires laboratories to establish procedures for identification, collection, indexing, access, storage, maintenance, amendment, and disposal of quality and technical records. This document defines the retention periods, archival strategy, disposal procedures, and format preservation requirements for all LIMS records.

## Retention Policy

### General Rules (ISO 17025 §8.1.1)

- **Minimum retention**: 4 years for all quality and technical records
- **Equipment records**: the maximum recalibration interval or 4 years, whichever is longer
- **Forensic case records**: per jurisdiction-specific requirements (typically 30+ years; consult legal counsel)
- **Audit trail records**: retained for at least as long as the longest-lived record they reference

### Retention Clock Start Date

| Record Type | Clock Starts From |
|---|---|
| Test/calibration records | Date of report issue |
| Equipment records | Date of last calibration or decommissioning |
| Forensic case records | Date of case closure |
| Personnel records | Date of employment termination |
| Nonconformance/CAPA | Date of closure |
| Audit trail events | Same as the governed record |

## Retention Schedule

| Record Type | Minimum Retention | Governing Requirement | Storage Format |
|---|---|---|---|
| Test records (results, worksheets, raw data) | 4 years | §8.1.1 | Database + PDF/A |
| Calibration certificates | Max recal interval or 4 years | §8.1.1 | Database + PDF/A |
| Equipment maintenance logs | Equipment lifetime + 4 years | §8.1.1 | Database |
| Personnel training records | Employment duration + 4 years | §6.2.5 | Database + PDF/A |
| Proficiency testing results | 10 years (recommended) | Best practice | Database + PDF/A |
| Forensic case records | Per jurisdiction (30+ years typical) | Forensic Module | Database + PDF/A |
| Internal audit records | 4 years | §8.1.1 | Database + PDF/A |
| Management review records | 4 years | §8.1.1 | Database + PDF/A |
| Nonconformance/CAPA records | 4 years from closure | §8.1.1 | Database |
| Customer complaints | 4 years from resolution | §7.9 | Database |
| Supplier evaluations | 4 years | §6.6 | Database |
| Audit trail | Same as longest referenced record | Data integrity | Database |
| Operational logs | 90 days | Internal policy | Log files (gzip) |

## Archival Strategy

Records move through three storage tiers based on age and access frequency:

### Tier 1 — Active (Online)

- **Age**: 0–1 year from creation
- **Storage**: primary relational database
- **Access time**: immediate (< 2 seconds)
- **Backup**: hourly incremental, daily full
- **Use case**: day-to-day laboratory operations, active cases, recent results

### Tier 2 — Near-Line Archive

- **Age**: 1–4 years
- **Storage**: compressed database partition or object storage (e.g. S3-compatible)
- **Access time**: within minutes (query triggers decompression/load)
- **Backup**: weekly full
- **Use case**: historical lookups, trend analysis, PT history, audit queries
- **Migration**: automated job moves records from Tier 1 to Tier 2 based on age

### Tier 3 — Cold Archive

- **Age**: 4+ years
- **Storage**: tape backup or glacier-class object storage
- **Access time**: within 48 hours (retrieval request required)
- **Backup**: annual verification copy
- **Use case**: regulatory or legal retrieval, long-term forensic case records
- **Migration**: automated job moves records from Tier 2 to Tier 3 based on age

### Integrity Checks

- **Tier 1**: continuous — database checksums, WAL verification
- **Tier 2**: monthly — hash verification of archived record batches
- **Tier 3**: quarterly — sample retrieval and hash verification of randomly selected batches
- **Hash algorithm**: SHA-256 computed at time of archival, stored in archival manifest

## Disposal

### Pre-Disposal Review

Before any records are disposed of:

1. Verify the retention period has expired by checking the retention clock start date
2. Confirm no active legal holds, ongoing investigations, or pending audits reference the records
3. Quality Manager reviews and approves the disposal batch
4. For forensic records: legal counsel must be consulted before disposal regardless of retention period

### Disposal Log

Every disposal action is recorded in the audit trail:

| Field | Description |
|---|---|
| `record_type` | Type of records being disposed |
| `date_range` | Date range of records in the disposal batch |
| `record_count` | Number of records disposed |
| `disposal_date` | Date disposal was executed |
| `approved_by` | Quality Manager who approved disposal |
| `legal_review` | Whether legal counsel was consulted (required for forensic) |
| `disposal_method` | `secure_delete` \| `crypto_erase` \| `physical_destruction` |
| `verification` | Confirmation that disposal was completed successfully |

### Disposal Methods

- **Database records**: secure deletion with verification that records are irrecoverable
- **Log files**: secure overwrite (multi-pass) or cryptographic erasure
- **Physical media** (tape, drives): degaussing or physical destruction with certificate of destruction
- **Cloud storage**: cryptographic erasure (delete encryption keys) with provider confirmation

## Format Preservation

To ensure archived records remain readable for the full retention period:

- **Preferred formats**: PDF/A (archival PDF), CSV, JSON, Markdown, plain text
- **Avoid**: proprietary binary formats, formats requiring specific software versions
- **Database exports**: periodic export of archived data to open formats (PDF/A for reports, CSV for tabular data)
- **Format migration**: when a storage format is deprecated, migrate affected records to a supported format before the old format becomes unreadable
- **Migration log**: all format migrations recorded in audit trail with before/after hash verification
- **Rendering test**: annually verify that archived records from each format can be opened and rendered correctly
