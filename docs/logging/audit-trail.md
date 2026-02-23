# ISO 17025 Compliance Audit Trail

**JTBD References**: JTBD-09-01 (records management), JTBD-09-02 (indelible records), JTBD-15-04 (audit trail integrity), JTBD-15-06 (forensic case records), JTBD-15-07 (chain of custody)

## Purpose

The audit trail is an immutable, append-only record of every action that affects data integrity, analytical results, or compliance status within the LIMS. It satisfies ISO 17025 §7.5.1 requirements for indelible records — preventing amendment or loss of original data while recording who made changes, when, and why.

This log must withstand legal and regulatory scrutiny, including use as evidence in forensic proceedings.

## Audit Event Schema

Every auditable action produces an event with the following structure:

```json
{
  "event_id": "UUID v4 — globally unique identifier for this event",
  "timestamp": "ISO 8601 UTC — server-generated, millisecond precision",
  "event_type": "enum — category of auditable event (see Event Types below)",
  "actor_id": "user ID or system process identifier",
  "actor_role": "role held by actor at time of action (e.g. analyst, reviewer, admin)",
  "resource_type": "sample | equipment | report | method | personnel | evidence | nonconformance | capa",
  "resource_id": "unique identifier of the affected resource",
  "action": "create | read | update | delete | approve | reject | sign | release | quarantine | transfer",
  "previous_value": "serialised original value (for updates/deletes) — null for creates",
  "new_value": "serialised new value (for creates/updates) — null for deletes",
  "reason": "mandatory free-text justification for updates and deletes",
  "correlation_id": "UUID linking this event to operational log entries",
  "digital_signature": "HMAC-SHA256 of event content using facility signing key",
  "chain_hash": "SHA-256 hash of this event concatenated with previous event chain_hash"
}
```

## Event Types

All auditable events in the system:

| Event Type | Description | Trigger |
|---|---|---|
| `sample_registered` | New sample entered into LIMS | Sample registration form submitted |
| `test_started` | Analysis work begun on sample | Analyst begins test execution |
| `result_recorded` | Analytical result entered | Result value saved |
| `result_amended` | Previously recorded result modified | Result edited (requires reason) |
| `report_generated` | Test report created | Report generation triggered |
| `report_approved` | Report reviewed and approved | Authorised signatory approves |
| `report_released` | Report issued to customer | Report marked as released |
| `equipment_calibrated` | Calibration performed/recorded | Calibration data entered |
| `equipment_quarantined` | Equipment taken out of service | Equipment status changed to quarantine |
| `method_changed` | Test method modified or versioned | Method record updated |
| `personnel_authorised` | Staff authorised for activity | Competency/authorisation granted |
| `evidence_received` | Forensic evidence received | Chain of custody initiated |
| `evidence_transferred` | Forensic evidence changes custody | Custody transfer recorded |
| `chain_of_custody_updated` | CoC record modified | Any CoC field changed |
| `access_granted` | User given system/facility access | Permission assigned |
| `access_revoked` | User access removed | Permission removed |
| `nonconformance_raised` | NC identified and recorded | NC form submitted |
| `capa_completed` | Corrective/preventive action closed | CAPA marked complete |

## Immutability

- The audit table permits **INSERT only** — no UPDATE or DELETE operations at the database level
- Database user credentials for the audit writer have only `INSERT` and `SELECT` grants
- Application code enforces append-only semantics; no ORM method exposes mutation of audit records
- Chain hashing links each event to its predecessor, creating a tamper-evident sequence

## Original Value Preservation

Per ISO 17025 §7.5.1, when any record is amended:

1. The **original value** is captured in `previous_value` and remains permanently visible
2. The **new value** is stored in `new_value`
3. A **reason** for the change is mandatory and recorded
4. The **actor** and **timestamp** of the amendment are recorded
5. Both original and amended values are displayed together in the UI with clear visual distinction

Deletion follows the same pattern — the original value is preserved in the audit event even after soft-deletion of the source record.

## Digital Signatures

- Each event is signed with **HMAC-SHA256** using the facility's signing key
- Signature input: deterministic JSON serialisation of all event fields except `digital_signature` and `chain_hash`
- Key management: facility signing key stored in a secrets manager, rotated annually, previous keys retained for verification
- Signature verification is performed during integrity checks and on-demand for individual events

## Chain Hashing (Tamper Detection)

Each event's `chain_hash` is computed as:

```
chain_hash = SHA-256(event_id + timestamp + event_type + actor_id + action + resource_id + previous_chain_hash)
```

- The first event in the chain uses a configured genesis hash
- **Periodic integrity check**: a scheduled job re-computes chain hashes from the genesis event forward
- **Alert on mismatch**: any break in the chain triggers a CRITICAL alert and locks the audit store for investigation
- **Verification frequency**: daily full-chain verification during low-activity window

## Query Capabilities

The audit store supports the following query patterns:

- **By resource**: all events for a specific sample, equipment item, or report
- **By actor**: all actions performed by a specific user within a date range
- **By date range**: all events within a specified time window
- **By event type**: all events of a given category (e.g. all `result_amended` events)
- **Full-text search**: search the `reason` field for keywords
- **Combined filters**: any combination of the above

Query results include pagination and are themselves logged (read access to audit data is auditable).

## Forensic Module Requirements

Per the Forensic Module, the audit trail must additionally:

- Identify **all analysts and reviewers** involved in each case
- Record the **date and time of every analysis stage** from evidence receipt to report release
- Support **case record review** by providing a complete, chronological view of all events related to a case
- Maintain **chain of custody** records with unbroken event sequences
- Be available for **court presentation** in human-readable format with integrity verification
