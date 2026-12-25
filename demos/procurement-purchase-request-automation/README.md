# Procurement & Purchase Request Automation

![Procurement Approval Architecture](../../assets/procurement-approval-architecture.png)

## Business scenario

An internal procurement team needs consistent purchase request validation, amount-based approvals and budget visibility before procurement handoff. The solution illustrates sequential routing and rechecking shared budget when final approval arrives.

## Reference policy

All example values are fictional and expressed in integer USD cents to avoid binary floating-point money calculations. Thresholds are inclusive.

| Amount | Required route |
| --- | --- |
| Below $1,000 | Department manager |
| $1,000 to below $5,000 | Department manager → finance controller |
| $5,000 and above | Department manager → finance controller → executive reviewer |

Initial fictional budget: Operations $9,000; Finance $5,000. The model checks funds on submission, then reserves budget at final approval. Pending requests **do not** hold funds. A budget conflict at final approval routes to manual review without a reservation. No real purchase, payment, obligation, PO or ERP record is created.

## Workflow

1. Validate requester, amount, currency, department and separation of duties.
2. Select the approved routing stages based on configured thresholds.
3. Record each decision in sequence. Any valid rejection closes the request without reserving funds.
4. At final approval, recheck budget and reserve only when funds remain.
5. Route an approved request to procurement handoff, or an insufficient-funds case to manual budget review.

## Sample scenarios

- PR-101: $5,500 approved through three stages; reserve $5,500.
- PR-102: $4,000 submitted while sufficient budget existed; after PR-101 reserves funds, final approval routes PR-102 to budget review. No second reservation is made.
- PR-103: $500 finance request rejected; finance budget is unchanged.
- Duplicate request event is ignored.

Expected remaining operations budget: **$3,500** (350,000 cents); expected finance budget: **$5,000** (500,000 cents). These are fictional sample calculations, not business outcomes.

## Run and resources

```bash
python -m automation_reference.cli procurement
python -m unittest discover -s tests -p test_reference.py -v
```

- [Power Automate implementation guide](implementation-guide.md)
- [Reference configuration](configuration/reference-config.json)
- [Sample event stream](sample-data/events.json)
- [Expected final state and audit](expected-output/result.json)
- [Planned cloud acceptance checks](testing/acceptance-tests.md)
- [Python reference model](../../automation_reference/procurement.py)
- [Shared event contract](../../docs/event-contract.md)

Offline business-rule logic is validated; native Approvals, SharePoint, transactional services and downstream procurement have not been tested.
