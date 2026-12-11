# Google Cloud storage boundary: verification record

**Status:** Prepared for an operator-approved live run. No real IAM result, cloud spending, resource deployment or teardown is claimed. Expected behavior below follows the proposed Terraform grants and assumes the test identities have no other effective access.

| Impersonated reader | Raw restricted marker | Approved training marker |
| --- | --- | --- |
| inference-reader | Expect allowed | Expect denied |
| training-reader | Expect denied | Expect allowed |
| no-grant-reader | Expect denied | Expect denied |

Run [the cloud exercise](../docs/cloud-lab.md) and preserve the sanitized, six-row output from its read-only checker. Record the tested Git revision, Terraform and gcloud versions, UTC time, role labels, observed result and denial reason. Include both exact-object positive controls and the negative-control reader. Record an unexpected result as observed. Authentication or missing-object failures are inconclusive.

**Outstanding:** dedicated project, regional and spending authorization, authenticated operator, reviewed real plan, six live outcomes, verification of teardown and billing review. The objects are manually curated. A successful cloud result would establish the effective read permissions in that project at that time; linking them to the application's training-selection decisions is a separate integration exercise.

Independent local checks passed for Terraform formatting and the shell checker's six simulated access results, including its handling of misleading errors. Terraform schema validation could not finish the Google provider handshake in the review environment. Run initialization, validation and a project-specific plan before provisioning.
