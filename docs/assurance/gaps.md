# Evidence still needed

Roles below are proposed owners for the fictional service. The local exercises provide a starting point for evidence requests.

| Open question | Owner | Evidence request and decision it supports |
| --- | --- | --- |
| How does production establish customer identity? | Identity lead | Identity-provider configuration, a login trace and token-validation settings. Verify how a real caller becomes the customer identifier used by the application. |
| Who can bypass an application check or change its code? | Platform lead | Effective developer, deployment, host, storage and emergency-access roles, access reviews and deployment records. Trace a privileged change from approval to release. |
| Who can authorize a production model release? | Release lead | Role assignments, change tickets, release gates and a version-specific event from a separate reviewer. Confirm separation of duties and denial before approval. |
| What establishes permission for each use? | Data steward | Executed terms, separate treatment of prompts, files and outputs, revocation history and a sampled sync into training. Reconcile permission references to actual agreements. |
| How long do all copies survive? | Data owner | Inventory of requests, outputs, journals, manifests and backups, approved retention schedule, deletion test and exceptions. Follow one record to its last retained copy. |
| Which Google services and dates does a provider report cover? | Supplier risk lead | Applicable report and bridge information, review record, relevant complementary controls, exceptions and owners. Document the provider presentation agreed with the auditor. |
| Can someone change production logs after an incident? | Operations lead | Evidence-store permissions, retention configuration, monitoring and a surviving trace after an abrupt loss. Establish integrity, continuity and retention beyond a graceful local shutdown. |

The matrix distinguishes locally exercised checks from these evidence requests. The public tests cover a local simulation at a point in time. [Control matrix](control-matrix.csv)

## Proposed AWS path

Before the first transfer, request the allowlist and rejection evidence, contractual authorization and region decision, effective exporter and reader permissions, destination and key policies, reconciliation/alert records, a deletion test that addresses copies and an applicable supplier-report review. Assign data governance, engineering, platform, operations and supplier risk to their respective evidence in the [change proposal](../changes/second-cloud.md). All of these requests remain open.
