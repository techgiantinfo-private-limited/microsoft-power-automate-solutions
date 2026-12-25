# Offline package validation

Executed the standard-library Python reference tests against all three models, using only local fictional fixtures. The actual command was:

```bash
python -m unittest discover -s tests -v
```

| Suite | Passed |
| --- | ---: |
| Shared event handling | 10 |
| Employee onboarding | 16 |
| Procurement | 18 |
| Document lifecycle | 18 |
| **Total** | **62** |

The [test log](offline-test-log.txt) records the run. Each complete event stream also has a regression test against the included expected output; independent unit assertions cover routes, budget calculations, task due dates, expiry, invalid inputs, replay and scenario-specific edge cases.

Cloud UAT criteria in the demos are plans only. No native Power Automate flows, SharePoint lists, approval connections, emails, document permissions or transactional cloud services were deployed or verified. The Python logic is in-memory and single-process, with trusted reference configuration. It is not production software.
