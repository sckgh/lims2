# Access Control Logging

**JTBD References**: JTBD-15-01 (security controls), JTBD-15-02 (access management), JTBD-15-03 (personnel access), JTBD-13-05 (system access controls)

## Overview

Access control logging covers three domains: physical facility access, digital system access, and record-level access. Each domain produces audit events that feed into the main audit trail. The Forensic Module imposes additional requirements for evidence area access and device registers.

## Facility Access Logging (Physical)

Physical access events are captured from access control hardware (card readers, biometric scanners) and integrated into the LIMS audit trail.

### Log Schema

```json
{
  "event_id": "UUID",
  "timestamp": "ISO 8601 UTC",
  "event_type": "facility_access",
  "person_id": "staff or visitor identifier",
  "access_point": "door/gate identifier (e.g. LAB-ENTRY-01, EVIDENCE-ROOM-02)",
  "access_device_id": "card/token/key identifier used",
  "direction": "entry | exit",
  "authorisation_type": "permanent | temporary | emergency",
  "granted": true,
  "facility_zone": "reception | laboratory | evidence_storage | office | server_room"
}
```

### Emergency Access

- Emergency access events carry `authorisation_type: "emergency"` and are flagged for mandatory post-event review
- A review task is auto-generated and assigned to the Facility Manager
- Review must be completed within 24 hours, documenting: reason for emergency access, areas accessed, duration, any items removed or altered
- Sign-off by an authorised director is required to close the review

### Visitor and Contractor Access

- All visitors and contractors require pre-authorisation by a director-level staff member
- Log captures: `authorising_person`, `areas_permitted` (list), `purpose_of_visit`, `escort_required` (boolean), `escort_id`
- Time in and time out recorded; discrepancies (no exit recorded) trigger next-day review
- Visitor access to evidence areas requires Forensic Module approval

### After-Hours Access

- Access events outside defined business hours (configurable per facility) are automatically flagged
- Flagged events appear in the daily access review report
- Repeated after-hours access by the same person triggers a review by the Quality Manager

## System Access Logging (Digital)

### Authentication Events

```json
{
  "event_id": "UUID",
  "timestamp": "ISO 8601 UTC",
  "event_type": "system_access",
  "action": "login | logout | login_failed | session_timeout | password_changed",
  "user_id": "username or email",
  "ip_address": "client IP",
  "session_id": "session identifier",
  "authentication_method": "password | mfa | sso | api_key",
  "user_agent": "browser/client identifier"
}
```

### Failed Login Handling

- Failed login attempts are logged with the attempted `user_id` and `ip_address`
- After **5 consecutive failures** for the same user: account locked for 30 minutes, alert sent to system administrator
- After **10 consecutive failures** from the same IP: IP temporarily blocked, security alert raised
- All lockout events are recorded in the audit trail

### Privilege Escalation

- Role changes (e.g. analyst → senior analyst) logged with: `previous_role`, `new_role`, `granted_by`, `effective_date`
- Permission grants and revocations logged individually
- Temporary elevated privileges: `expiry_date` required, auto-revocation on expiry, logged

### Session Management

| Policy | Value |
|---|---|
| **Idle timeout** | 30 minutes (configurable per role) |
| **Absolute timeout** | 12 hours |
| **Concurrent sessions** | 1 per user (second login terminates first, with notification) |
| **Session binding** | Session bound to IP and user-agent; change triggers re-authentication |

## Record Access Logging

### Read Access

- Read access to **all records** is logged at minimum with: `user_id`, `resource_type`, `resource_id`, `timestamp`
- Read access to **sensitive records** (forensic evidence, draft reports, personnel files) is logged with additional detail: `access_justification` (required via UI prompt)
- Bulk read operations (e.g. report exports, data downloads) logged with record count and filter criteria

### Export and Download

- Every data export or download event is logged:
  ```json
  {
    "event_type": "data_export",
    "user_id": "analyst.smith",
    "export_format": "CSV | PDF | JSON | XLSX",
    "record_count": 150,
    "filter_criteria": "date_range: 2024-01-01 to 2024-06-30, sample_type: water",
    "justification": "quarterly report preparation"
  }
  ```
- Exports of forensic data require supervisor approval before download is permitted

### Print Events

- Print events for regulated reports are logged: `user_id`, `report_id`, `report_type`, `print_destination`, `copy_number`
- Controlled copy numbering for official reports

## Access Device Register (Forensic Module)

Per the Forensic Module, a register of all physical access devices is maintained:

| Field | Description |
|---|---|
| `device_id` | Unique identifier for the access device |
| `device_type` | key \| access_card \| token \| biometric_template |
| `assigned_to` | Person ID of current holder (null if unassigned) |
| `areas_accessible` | List of facility zones this device grants access to |
| `issued_date` | Date device was issued |
| `returned_date` | Date device was returned (null if active) |
| `status` | active \| suspended \| returned \| lost \| destroyed |
| `notes` | Free text for special conditions |

- Lost devices: immediately deactivated, security review triggered, replacement issued with new `device_id`
- Departing staff: all devices must be returned and recorded before final day; HR process includes device checklist

## Access Review

- **Quarterly review**: all user access rights reviewed by department managers and Quality Manager
- **Annual review**: full access audit including facility access, system roles, and device register
- **Departing staff**: access revoked on last working day; revocation logged in audit trail
- **Role changes**: access rights reviewed and adjusted when staff change roles
- **Review records**: each review produces a signed-off report stored in the quality management system
