# Offline event contract

All streams are JSON arrays of objects. The CLI consumes them in the file's order. This is a trusted test fixture interface, not an API endpoint.

| Field | Type | Rule |
| --- | --- | --- |
| event_id | nonempty string | Unique across the run; exact duplicate is ignored, conflicting content rejected |
| type | nonempty string | One of the model's documented event types |
| case_id | nonempty string | Correlates all actions for a business record |
| date | YYYY-MM-DD | Strict calendar date, same or later than last accepted event in the stream |
| payload | object | Fields required by event type; missing payload defaults to empty |

Example:

```json
{
  "event_id": "ON-01",
  "type": "submit",
  "case_id": "EMP-REQ-01",
  "date": "2027-01-04",
  "payload": {
    "employee_id": "EMP-101",
    "department": "operations",
    "start_date": "2027-01-08"
  }
}
```

The event engine fingerprints complete JSON objects (canonical key order). Replays of the same event do not repeat business effects, even if the original was rejected; a corrected event must use a fresh event ID. A reused ID with changed content is rejected. The reference engine rejects events dated before the last accepted event (same-day events retain input order). This date rule is a simplifying fixture convention; real services need an explicit event ordering and late-arrival policy.

Malformed envelope errors stop a CLI run. Business-rule errors are recorded with a stable code and leave the business state unchanged. Accepted events commit their draft state and report symbolic effect names. Effects are not calls to external systems. An audit record includes event ID, type, case, date, result and effect names or reason code, rather than raw input. State includes synthetic IDs and approval history. Output demonstrates auditability, not immutable or production-grade logs.

## Supported event operations

| Model | Event | Payload |
| --- | --- | --- |
| Onboarding | submit | employee_id, department, start_date |
| Onboarding | complete_task | task_id, actor |
| Onboarding | tick | empty object |
| Procurement | submit | department, requester, amount_cents (positive integer), currency |
| Procurement | decide | actor, decision (approve/reject) |
| Documents | submit | version (positive integer), category, owner, expiry_date |
| Documents | decide | version, actor, decision (approve/reject) |
| Documents | tick | empty object |

A tick is a locally modeled scheduled evaluation for one case. A real scheduled flow would enumerate eligible records using pagination, issue uniquely identified evaluation events, and reconcile failures. All dates represent fictional business calendar dates, not time-of-day or time-zone policy.

## Boundaries

The models are single-process/in-memory; they do not persist state across CLI invocations, authenticate actors, validate arbitrary untrusted configuration, support simultaneous writers, enforce external authorization, or implement real notifications. The config and fixtures must be trusted, use the provided schema, and be reviewed before alteration. Real systems need authenticated source events, server-side identity mapping, durable deduplication, atomic transitions, retries with effect-specific idempotency keys, and a governed business calendar.
