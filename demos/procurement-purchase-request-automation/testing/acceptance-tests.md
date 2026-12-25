# Planned Power Automate Cloud acceptance tests

These checks require a test tenant and a sandbox budget service. They have not been executed.

| ID | Scenario | Expected tenant result |
| --- | --- | --- |
| PR-UAT-01 | Valid purchase below finance threshold | Department approval only |
| PR-UAT-02 | Exactly $1,000 | Department then finance |
| PR-UAT-03 | Exactly $5,000 | Department, finance then executive |
| PR-UAT-04 | Zero/negative/invalid amount | Invalid request rejected |
| PR-UAT-05 | Wrong currency or unknown department | No approval/reservation |
| PR-UAT-06 | Insufficient funds at intake | Exception; no reservation |
| PR-UAT-07 | Requester equals assigned approver | Separation-of-duties exception |
| PR-UAT-08 | Wrong approver or stale stage decision | Response rejected, no state change |
| PR-UAT-09 | Manager rejects | Closed; no reservation |
| PR-UAT-10 | Intermediate approval | Next stage only; no reservation |
| PR-UAT-11 | All approvals with funds available | One reservation and internal handoff |
| PR-UAT-12 | Two requests individually affordable but jointly over budget | No overspend; one routes to budget review |
| PR-UAT-13 | Concurrent final approval responses | Atomic ledger prevents double reservation |
| PR-UAT-14 | Reserve call times out after commit | Lookup/reconcile same reservation key before retry |
| PR-UAT-15 | Replayed approval or handoff error | No duplicate reserve or outbound handoff |
| PR-UAT-16 | Unapproved identity attempts data changes | Access policy blocks changes |
| PR-UAT-17 | Approval timeout or absent reviewer | Controlled exception/escalation, never silent approval |

Record observed result, flow run reference, budget ledger evidence and reviewer approval before enabling a live process.
