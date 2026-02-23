# Workflow Architecture Overview

## Purpose

Workflows orchestrate laboratory processes end-to-end within the LIMS,
ensuring every operation—from sample receipt through report release—is
traceable, auditable, and compliant with NATA/ISO 17025 requirements.

## Target Platforms

| Platform | Version | Role |
|---|---|---|
| **Prefect** | 2.x | Primary orchestration engine for event-driven and scheduled flows |
| **Apache Airflow** | 2.x | Alternative DAG-based orchestration for scheduled batch processes |

Both platforms are supported; workflow definitions use a platform-neutral
YAML stub that maps to either engine's task/flow model.

## Design Principles

1. **Auditability** — every step writes to the audit log with timestamp,
   actor, action, and outcome.
2. **Failure handling** — tasks emit notifications on failure (email, Teams,
   webhook) and transition to a defined error state.
3. **Idempotency** — tasks can be safely retried without side effects;
   duplicate calls produce the same result.
4. **Retry logic** — transient failures retry with exponential back-off
   (default 3 attempts, configurable per task).
5. **Human-in-the-loop** — approval steps pause execution and await an
   authorised actor's decision before proceeding.

## Naming Convention

All workflows follow the pattern:

```
lims.<domain>.<process>
```

Examples: `lims.sample.intake`, `lims.calibration.cycle`,
`lims.forensic.evidence`.

## Common Patterns

- **Human-in-the-loop approvals** — workflow pauses at approval gates,
  sends notification, resumes on authorised signatory action.
- **Scheduled triggers** — cron-style schedules for calibration,
  equipment checks, management review, PT enrolment.
- **Event-driven triggers** — database events or API calls initiate
  workflows (sample arrival, nonconformance detection, evidence submission).

## Integration Points

| System | Integration |
|---|---|
| LIMS database | Read/write sample, equipment, calibration, and result records |
| Notification system | Email, Teams, webhook alerts for task assignments and failures |
| Audit log | Append-only record of every workflow step execution |
| Jupyter notebooks | Linked analysis notebooks for uncertainty, trends, and statistics |
| Report templates | Populated by workflows to generate certificates and reports |

## Workflow Catalogue

| # | Workflow | File | Trigger | Description |
|---|---|---|---|---|
| 1 | Sample Intake | [`sample-intake.md`](sample-intake.md) | Event | Register incoming samples, assign IDs, verify method availability |
| 2 | Test Execution | [`test-execution.md`](test-execution.md) | Event | Execute tests, review data, approve and release reports |
| 3 | Calibration Cycle | [`calibration-cycle.md`](calibration-cycle.md) | Scheduled | Manage periodic calibration of equipment and reference standards |
| 4 | Equipment Assurance | [`equipment-assurance.md`](equipment-assurance.md) | Scheduled | Intermediate checks and performance monitoring of equipment |
| 5 | Proficiency Testing | [`proficiency-testing.md`](proficiency-testing.md) | Scheduled + Event | Enrol in PT programs, perform testing, evaluate results |
| 6 | Forensic Evidence | [`forensic-evidence.md`](forensic-evidence.md) | Event | Chain-of-custody management for forensic evidence lifecycle |
| 7 | Nonconformance & CAPA | [`nonconformance-capa.md`](nonconformance-capa.md) | Event | Record, investigate, and resolve nonconformances |
| 8 | Management Review | [`management-review.md`](management-review.md) | Scheduled | Annual management review inputs, meeting, and action tracking |

## Cross-References

- **JTBD specifications** — each workflow file references the JTBD IDs it
  implements (see `specs/jtbd/` directory).
- **Templates** — report and certificate templates referenced by workflows
  are defined in `docs/templates/`.
- **Data model** — entity definitions consumed by workflows are in
  `docs/data-models/`.
