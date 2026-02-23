# Operational Logging Specification

**JTBD References**: JTBD-13-01 (computerised system controls), JTBD-13-04 (system monitoring)

## Log Levels

| Level | LIMS Context | Examples |
|---|---|---|
| `DEBUG` | Detailed diagnostic information for developers | SQL queries, API request/response bodies, intermediate calculation steps, template rendering details |
| `INFO` | Routine successful operations | Sample registered, test started, report generated, calibration recorded, user logged in |
| `WARNING` | Potential issues requiring attention | Equipment calibration due within 30 days, PT deadline approaching, disk space below 20%, slow query detected (>2 s) |
| `ERROR` | Operation failures that affect a single request | Database connection lost, calculation failed validation, report generation error, external API timeout |
| `CRITICAL` | System-level failures requiring immediate action | Data corruption detected, security breach attempt, complete database outage, audit chain integrity failure |

## Log Format

All operational logs are structured JSON, one object per line:

```json
{
  "timestamp": "2024-07-15T09:23:41.127Z",
  "level": "INFO",
  "logger": "lims.samples.registration",
  "message": "Sample registered successfully",
  "correlation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "user_id": "analyst.jones",
  "module": "registration",
  "function": "register_sample",
  "extra": {
    "sample_id": "S-2024-00451",
    "sample_type": "water"
  }
}
```

**Required fields**: `timestamp`, `level`, `logger`, `message`, `correlation_id`.
**Timestamps**: ISO 8601 UTC, millisecond precision, server-generated.

## Log Rotation

- **Rotation**: daily at midnight UTC
- **Retention**: 90 days for operational logs
- **Compression**: gzip after 1 day
- **Naming**: `lims-operational-YYYY-MM-DD.log.gz`
- **Max file size**: 500 MB per day (secondary rotation trigger)

## Sensitive Data Policy

- **NEVER** log: passwords, API tokens, session secrets, authentication credentials
- **NEVER** log: PII beyond `user_id` (no names, emails, phone numbers)
- **Mask** in DEBUG: sample identifiers in verbose trace logs (show last 4 chars only)
- **Redact**: any client-supplied data before logging at DEBUG level

## Performance

- **Async logging**: use `QueueHandler` / `QueueListener` to avoid blocking lab operations
- **Buffer size**: 1000 log records before flush
- **Flush policy**: flush every 5 seconds or when buffer is full, whichever comes first
- **Overhead target**: logging adds < 1 ms per request at INFO level

## Monitoring Integration

- **Alerting**: ERROR and CRITICAL events trigger alerts via configured channels (email, webhook)
- **Dashboards**: WARNING trend visualisation — track calibration warnings, resource warnings over time
- **Metrics**: count of errors per module per hour, p99 response times from log timestamps
- **Health check**: log pipeline health verified every 60 seconds

## Python Configuration

```yaml
# logging_config.yaml
version: 1
disable_existing_loggers: false

formatters:
  json:
    class: lims.logging.JsonFormatter
    format: "%(message)s"

filters:
  correlation:
    class: lims.logging.CorrelationFilter

handlers:
  console:
    class: logging.StreamHandler
    level: INFO
    formatter: json
    filters: [correlation]
    stream: ext://sys.stdout
  file:
    class: logging.handlers.TimedRotatingFileHandler
    level: DEBUG
    formatter: json
    filters: [correlation]
    filename: /var/log/lims/lims-operational.log
    when: midnight
    interval: 1
    backupCount: 90
    encoding: utf-8
  queue:
    class: logging.handlers.QueueHandler
    queue: lims.logging.log_queue
    handlers: [file]

loggers:
  lims:
    level: DEBUG
    handlers: [console, queue]
    propagate: false

root:
  level: WARNING
  handlers: [console]
```

Load with:

```python
import logging.config
import yaml

with open("logging_config.yaml") as f:
    config = yaml.safe_load(f)
logging.config.dictConfig(config)
```

## Testing

- **Log assertions**: use `assertLogs` context manager in unit tests to verify expected log output
- **Level override**: set `LIMS_LOG_LEVEL` environment variable to override log level without config change
- **Structured output**: test that JSON output is parseable and contains required fields
- **Sensitive data**: test suite includes checks that passwords/tokens never appear in log output
