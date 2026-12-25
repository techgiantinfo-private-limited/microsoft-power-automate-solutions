# Planned Power Automate Cloud acceptance tests

The following native tests await authorized tenant access and have not been executed.

| ID | Scenario | Expected tenant result |
| --- | --- | --- |
| DR-UAT-01 | Valid version 1 policy | Review request to document reviewer |
| DR-UAT-02 | Valid procedure | Single required review stage |
| DR-UAT-03 | Missing/invalid expiry or category | No review; validation exception |
| DR-UAT-04 | Owner is also reviewer | Conflict rejected |
| DR-UAT-05 | First version not 1 or skipped counter | Version validation fails |
| DR-UAT-06 | Submit version 2 during version 1 review | Archive version 1 and restart routing |
| DR-UAT-07 | Version 1 late approval | No change to version 2 |
| DR-UAT-08 | Unauthorized reviewer response | No state transition |
| DR-UAT-09 | First policy reviewer approves | Second stage requested only once |
| DR-UAT-10 | All required reviewers approve | Approved status tied to exact file version |
| DR-UAT-11 | Valid rejection | Rejected review, no automatic publish |
| DR-UAT-12 | Renewal window reached for approved case | One notification per version |
| DR-UAT-13 | Daily recurrence repeats | No duplicate renewal effect |
| DR-UAT-14 | Expiry date reached while approved or pending | Expired once; manual-review effect |
| DR-UAT-15 | Approval response on/after expiry | Response cannot approve expired version |
| DR-UAT-16 | File edited while approval is being processed | Exact version binding protects new revision |
| DR-UAT-17 | Unauthorized reader accesses sensitive document | Existing document access policy enforced |
| DR-UAT-18 | Notification provider timeout | Reconciliation avoids duplicate outbound effects |

Save observed results, correlation IDs, reviewer evidence and authorized tenant approval before production release.
