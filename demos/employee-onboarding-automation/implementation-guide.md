# Implementation guide — Employee onboarding

## Proposed SharePoint resources

| List | Suggested fields (business-level schema) |
| --- | --- |
| OnboardingRequests | CaseId (unique text), EmployeeId (unique text subject to rehire policy), Department (choice), StartDate (date), Status (choice), CreatedBy (person), CorrelationId (text) |
| OnboardingTasks | TaskKey (unique CaseId + TaskId), CaseId (text or lookup), TaskId (text), AssignedTo (person/group governed by policy), DueDate (date), Status (choice), CompletedDate (date), ReminderSent (yes/no), EscalationSent (yes/no) |
| TaskTemplates | Department (choice including Common), TaskId (text), OwnerMapping (controlled role), OffsetDays (integer), Active (yes/no) |

Use the shared state, event and effect ledgers described in the [governance guide](../../docs/cloud-implementation-and-governance.md). Template IDs must be unique within the merged checklist; validate mapping changes before publication. Avoid storing passwords, identity secrets or unnecessary personal data.

## Proposed cloud flows

### A. Request intake

- Trigger: SharePoint — When an item is created, restricted to the request list.
- Retrieve the canonical request; resolve the employee identifier and start date under HR policy. Reject an unknown department, blank ID, past start or already-open duplicate case. The sample model disallows a second case for any same employee ID; a live rehire policy may allow it with a new engagement ID.
- Retrieve the approved common + department task template records. For each, calculate the due date from the start date and integer offset; use a date-only representation in the agreed business time zone.
- Materialize the case and task rows using deterministic unique keys. Do not create duplicate tasks if a flow is retried. Use an atomic or recoverable creation strategy: if the case exists but some tasks are missing, reconcile the missing rows and prevent premature completion.
- Set the case to In Progress only after checklist generation is confirmed. Enqueue task assignment notifications, then audit the change.
- Route invalid requests to an exception queue with sanitized reason, not to provisioning actions.

### B. Task completion

- Trigger: a controlled task-completion submission or appropriately gated task modification. Verify the current persisted case and task state.
- Verify the submitter is the assigned authorized owner (using actual identity, not the fixture role string). Reject stale, repeated or unauthorized completion.
- Set task status and completion date. Recalculate the case status from all required persisted tasks; complete only when none are pending.
- Record the event and send any approved completion notice using a stable effect ID.

### C. Scheduled follow-up

- Trigger: a daily recurrence aligned with the chosen calendar policy.
- Query open cases and pending tasks, paginate records, and calculate days overdue. A reminder is due at least one calendar day after the due date; escalation is due at three days overdue in the sample policy.
- Use separate idempotency keys for each task's reminder and escalation. If the first observed day is already three days overdue, both become eligible in the reference model. A live organization can adopt a different notification policy.
- Skip completed tasks/cases. Reconcile notification delivery before marking effects as dispatched. Route escalation to a controlled owner or manager queue.

## State and external effects

Case: In Progress → Complete. Task: Pending → Complete. The offline model reports symbolic task assignment, reminder, escalation and completion effects; real notifications and changes must be independently authorized. A failed delivery should not re-create the case or task. This sample intentionally excludes account creation, access grant, equipment shipment and rehire handling.

## Native acceptance

Configure the actual lists, roles, connections and test accounts. Use the [planned acceptance cases](testing/acceptance-tests.md) in a sandbox and record the observed results. See [Microsoft Learn — cloud flows](https://learn.microsoft.com/en-us/power-automate/) for connector setup.
