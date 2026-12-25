# Employee Onboarding Automation

![Employee Onboarding Architecture](../../assets/employee-onboarding-architecture.png)

## Business scenario

HR needs a consistent onboarding checklist whenever a new employee joins. The proposed flow coordinates HR record setup, IT access requests, department orientation and overdue follow-up without treating an onboarding request as permission to automatically grant access.

## Workflow

1. Capture a new employee request and validate the employee identifier, department and start date.
2. Create a single case and a department-specific set of tasks, each with an assigned role and calculated due date.
3. Accept completion only from the expected task owner. Preserve independent task status.
4. Check pending due dates on a schedule; emit one reminder after the due date and one escalation after the configured threshold.
5. Complete onboarding when all required tasks are marked complete.

The included model does not create real employee accounts or provision access.

## Reference data and outputs

The policy defines two common tasks, plus a department-specific orientation task. Dates are calendar days, not working days. Employee IDs and roles are fictional. A submitted employee ID cannot create a second onboarding case in the simulation.

| Sample scenario | Expected logical result |
| --- | --- |
| New operations employee | Three pending tasks with due dates relative to start |
| Replay of submission | No duplicate case or tasks |
| Correct HR completion | HR task complete |
| Wrong actor tries IT completion | Rejected; IT task remains pending |
| Scheduled overdue checks | One reminder and escalation per eligible task |
| Remaining tasks complete | Case marked complete |

## Run and resources

From the repository root:

```bash
python -m automation_reference.cli onboarding
python -m unittest discover -s tests -p test_reference.py -v
```

- [Power Automate implementation guide](implementation-guide.md)
- [Reference configuration](configuration/reference-config.json)
- [Sample event stream](sample-data/events.json)
- [Expected final state and audit](expected-output/result.json)
- [Planned cloud acceptance checks](testing/acceptance-tests.md)
- [Python reference model](../../automation_reference/onboarding.py)
- [Shared event contract](../../docs/event-contract.md)

The model is executable offline, but the illustrated cloud workflow is proposed and has not been run in Power Automate.
