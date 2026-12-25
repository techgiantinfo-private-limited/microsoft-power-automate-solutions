# Planned Power Automate Cloud acceptance tests

These are **not executed cloud tests**. The offline unit tests are separate.

| ID | Scenario | Expected tenant result |
| --- | --- | --- |
| ON-UAT-01 | Submit valid operations request | One case and three unique checklist rows |
| ON-UAT-02 | Submit finance request | Finance orientation assigned, not operations |
| ON-UAT-03 | Submit invalid department | Exception record; no checklist or access grant |
| ON-UAT-04 | Replay the same trigger | No duplicate task or notification effect |
| ON-UAT-05 | Fail halfway through task creation | Retry/reconciliation completes only missing rows |
| ON-UAT-06 | Assigned owner completes one task | Task completed; overall case remains open |
| ON-UAT-07 | Unassigned account attempts completion | Unauthorized change denied and logged |
| ON-UAT-08 | All required tasks complete | Case complete; completion effect emitted once |
| ON-UAT-09 | Before or on due date | No overdue reminder |
| ON-UAT-10 | First day overdue | One reminder effect |
| ON-UAT-11 | Three days overdue | One escalation effect, repeat runs do not duplicate |
| ON-UAT-12 | Notification provider timeout | Reconcile uncertain delivery; no duplicate task |
| ON-UAT-13 | Completed task/case in scheduler | No overdue message |
| ON-UAT-14 | Concurrent updates to two tasks | Consistent final case state |
| ON-UAT-15 | Restricted request data | Access control and sanitized run history verified |

Record observed result, flow run reference, date, tester and evidence in the target test environment before deployment.
