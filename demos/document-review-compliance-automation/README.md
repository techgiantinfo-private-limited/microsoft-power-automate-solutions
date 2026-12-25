# Document Review & Compliance Automation

![Document Review Architecture](../../assets/document-review-architecture.png)

## Business scenario

Teams need a controlled document review lifecycle with consistent metadata, version-specific approval, renewal reminders and expiry follow-up. This demonstration models status and review decisions rather than publishing or certifying documents.

## Reference policy

- A policy document requires sequential document reviewer and compliance reviewer decisions; a procedure requires a document reviewer only.
- Every new submission uses the next positive integer review version. A revised submission supersedes the active review and archives prior status and decisions.
- Review decisions must match the current version and expected reviewer. Approval is allowed only before expiry.
- A scheduled check sends one renewal reminder for the approved version when 30 or fewer calendar days remain, provided expiry has not been reached.
- At expiry, an approved or in-review version becomes expired and routes to manual review. Rejected versions remain rejected.

The “compliance” terminology is a conceptual review process; it is not a claim of regulatory compliance.

## Workflow

1. Capture a new review submission from controlled document metadata.
2. Validate version, category, owner, assigned reviewer roles and expiry date.
3. Route the review through the required stages and capture decisions against the current version.
4. If a revised version arrives, archive the previous review. Reject any stale decision.
5. Evaluate approved or in-review cases on a schedule; emit renewal or expiry effects.

## Fictional sample

Document DOC-101 starts review at version 1, then version 2 is submitted. A late decision for version 1 is rejected. Version 2 passes both reviewers, generates one renewal reminder, and reaches expired status on its expiry date. Prior version review evidence remains in the model's archive.

## Run and resources

```bash
python -m automation_reference.cli documents
python -m unittest discover -s tests -p test_reference.py -v
```

- [Power Automate implementation guide](implementation-guide.md)
- [Reference configuration](configuration/reference-config.json)
- [Sample event stream](sample-data/events.json)
- [Expected final state and audit](expected-output/result.json)
- [Planned cloud acceptance checks](testing/acceptance-tests.md)
- [Python reference model](../../automation_reference/documents.py)
- [Shared event contract](../../docs/event-contract.md)

The offline model uses synthetic metadata only; no documents are uploaded, edited, published, restricted or deleted.
