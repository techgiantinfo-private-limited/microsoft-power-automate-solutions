# Implementation guide — Procurement and purchase requests

## Proposed business records

| Resource | Suggested fields (business-level schema) |
| --- | --- |
| PurchaseRequests (SharePoint list) | RequestId (unique text), Department, Requester (person), AmountMinorUnits (integer), Currency, Status, CurrentStage (integer), ApprovalCorrelationId, ReservationId |
| RoutingPolicy (controlled list or configuration) | Department, ManagerPrincipalId, FinancePrincipalId, ExecutivePrincipalId, FinanceThresholdMinorUnits, ExecutiveThresholdMinorUnits, Currency, PolicyVersion |
| ApprovalHistory (append-oriented record store) | RequestId, Stage, Decision, VerifiedApproverId, ResponseTime, ApprovalId, PolicyVersion |
| Budget ledger (transactional store) | Department, FiscalPeriod, Currency, AvailableMinorUnits, ReservationId, ReservationAmount, RequestId (unique reservation reference) |

The offline model has one fictional budget period per department. The real organization must define fiscal periods, taxes, conversion, reservation release/reversal, approval delegation and currency precision. Confirm these policies with finance owners. Do not interpret illustrative thresholds as financial advice or organizational controls.

## Proposed cloud flows

### A. Intake and routing

- Trigger: SharePoint — When an item is created for an approved intake list.
- Validate department, positive integer minor-unit amount, approved currency and requester identity.
- Resolve approvers using trusted policy and directory identities. Reject self-approval or overlapping stage assignments under the sample policy. Store routing policy/version and the selected stages with the case.
- Check current availability as an intake gate; this is an informational check, not a reserve. Set Pending and enqueue the first approval.
- Create a correlated Approvals request using a verified approver account and request details. For a short-running demonstration, Microsoft Learn's sequential approval pattern can be adapted. For real long-running cases, persist approval and stage state between runs.

### B. Decision processing

- Bind each authenticated approval response to RequestId, ApprovalId and expected stage. Verify the respondent against the chosen approver; reject responses for a different case or stage. Map only explicit approve/reject responses to business decisions.
- Rejection: set Rejected, write decision history, stop remaining stages, do not reserve funds.
- Approval with stages remaining: record response and advance the stage once. Create the next approval with a unique effect key.
- Final approval: invoke the authorized transactional budget service. Check current availability, create the reservation once, update balance, and persist the approved outcome/outbox atomically in that service (or implement a documented recoverable state-machine protocol). Ordinary independent SharePoint updates are not a safe transaction for this operation.
- If the reservation reports insufficient funds, mark Budget Review and enqueue manual review. Do not send procurement handoff until a confirmed reservation exists. If a timeout leaves reservation status uncertain, look up the reservation by its stable key and reconcile before retrying.
- The simulation is single-threaded and uses a draft state transaction within a process. It cannot prove multi-writer or cross-service atomicity.

## State model

Pending → Pending (next stage), Rejected, Approved, or Budget Review. Approved here means the modeled internal request and reservation are complete, not purchase execution. Budget Review is terminal in the sample; a live workflow needs a separate controlled resolution process. The design does not automate payment or generate a legally binding purchase order.

## Native acceptance

Test using a sandbox budget ledger and two concurrent requests against the same budget, including an ambiguous timeout and repeated final decision. Confirm reconciliation and an atomic reserve. Follow the [planned acceptance checks](testing/acceptance-tests.md) and [governance guide](../../docs/cloud-implementation-and-governance.md).

Microsoft resource: [Sequential approvals with Power Automate](https://learn.microsoft.com/en-us/power-automate/sequential-modern-approvals).
