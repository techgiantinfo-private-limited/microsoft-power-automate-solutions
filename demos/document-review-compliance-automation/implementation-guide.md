# Implementation guide — Document review and compliance

## Proposed Microsoft 365 resources

| Resource | Suggested fields (business-level schema) |
| --- | --- |
| ControlledDocuments (SharePoint library) | DocumentKey (stable unique text), Category (choice), DocumentOwner (person), ExpiryDate (date), ReviewSubmissionVersion (positive integer), ReviewStatus (choice) |
| DocumentReviewCases | CaseId, DocumentKey, ReviewSubmissionVersion, SharePointVersionReference (text), Status, CurrentStage, ReviewerMappingVersion, ExpiryDate, RenewalReminded |
| ReviewHistory | CaseId, ReviewSubmissionVersion, ReviewerPrincipalId, Decision, DecisionDate, ApprovalId |
| ReviewerPolicy | Category, OrderedReviewerRoles, RenewalWindowDays, PolicyVersion |

The simulation's integer review submission version is a business counter, not SharePoint's native file version label. In a real flow bind the business review version to the exact SharePoint file version or immutable approved snapshot. A metadata-only edit or flow-owned update must not accidentally increment the review version.

## Proposed cloud flows

### A. Review submission

- Trigger from a controlled review submission event (for example a request-list item or appropriately gated document metadata change). Avoid starting approvals from all file-modified events without conditions.
- Resolve file identifier and exact submitted version. Read metadata and verify owner, category, required expiry date and reviewer configuration. The owner cannot occupy a reviewer stage under the sample policy.
- For a first submission require business review version 1. Later submissions use the next integer and archive the prior review and decision history. Cancel or supersede pending approval correlations for prior versions where supported; never allow their late decisions to modify the current version.
- Persist the case with In Review status, selected reviewer stages, expected version, expiry and exact version reference. Request the first approval with restricted document access and minimal necessary detail. Do not broadly share the file or attach sensitive content to messages.

### B. Review decision

- Resolve the actual Approvals response identity. Compare approval correlation, expected reviewer, current stage, submitted version and current persisted state.
- If the response is for a stale version or arrives on/after expiry, prevent state transition and send an exception for review.
- Record an authenticated decision with audit history. Reject ends that review. Approve advances to the next stage or sets Approved if all stages are complete.
- Approval is a review status only. Publishing, access changes, retention enforcement and deletion require independent authorization and are outside scope.

### C. Renewal and expiry

- Use a scheduled recurrence to query In Review and Approved cases.
- If the expiry date is reached, mark Expired once and enqueue the owner/manual-review effect.
- Otherwise, if approved and within the configured notice window, enqueue a renewal notification with an idempotency key bound to document and review version. Record effect delivery or reconcile failure before a retry.
- New review versions reset their own renewal flag. Prior history remains retained according to governance policy.

## State model

In Review → In Review (next stage), Rejected, Approved or Expired. Approved → Expired. A later submission creates the next current version and archives the previous review. Exact version binding, atomic compare-and-set or a transactional service is necessary to avoid a race between approval, file revision and expiry checks.

## Native acceptance

Validate version mapping against the actual library configuration, SharePoint permissions and real Approvals responses. Run the [planned acceptance tests](testing/acceptance-tests.md). Use [Microsoft Learn's document library approval guide](https://learn.microsoft.com/en-us/power-automate/trigger-sharepoint-library) and the [shared governance guide](../../docs/cloud-implementation-and-governance.md) as starting points.
