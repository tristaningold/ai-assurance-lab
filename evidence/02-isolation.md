# Customer ownership checks

**Scenario.** Alpha and Beta are fictional identities supplied by the demo. Each asks for the same saved result. We expect Alpha to receive the answer and Beta to receive a denial.

**Run.** From the repository root, with the project environment active, run `python -m lab.demo isolation`. One observed run printed:

```text
Result ID: e7fd8f6d-be14-4dcc-8256-e40b4711f63e
Alpha: allowed | MOCK | Describe the sample part. | A blue spacer for a tabletop display.
Beta: denied
```

**Tests.** Before adding the ownership check, Alpha's read succeeded and the Beta test detected a missing denial. After implementing the check, `python -m pytest -q` reported five passes including the Milestone 1 persistence test.

| Milestone 2 test | Observed outcome |
| --- | --- |
| test_owner_can_read_result | Alpha retrieved its original saved result, including its contents. |
| test_other_customer_cannot_read_result | Reading Alpha's result as Beta raised PermissionError. |
| test_forged_file_reference_is_denied | Beta's request using Alpha's source file was denied before records were written. |
| test_missing_result_is_not_returned | A well-formed but unknown result ID raised KeyError. |

The local interface distinguishes a missing result from a result owned by someone else. For a future public API, review outward error responses so they do not disclose which records exist.

I verified application ownership checks. I did not verify production authentication or resistance to a compromised host.

The first commit containing this note includes the tested code and tests.
