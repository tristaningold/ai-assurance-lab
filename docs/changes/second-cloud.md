# Proposed change: send selected job diagnostics to AWS

**Decision under review.** The current lab writes job events on the local host. The proposed production design would export a small diagnostic record to a private bucket in a vendor-owned AWS account so operations staff could investigate failed jobs after a worker retires. This proposal contains no AWS implementation or deployment.

## Proposed flow and ownership

1. A vendor-managed exporter reads completed job metadata and rejects unknown fields. Its allowlist contains job ID, a customer pseudonym, model version, status, and UTC event time. Prompts, filenames, source contents, generated answers, raw customer IDs and free-form exception messages stay out of the export.
2. A restricted transfer identity writes encrypted objects to a dedicated AWS S3 diagnostics bucket. The proposed destination is us-west-2 for this exercise. Data governance must verify contractual transfer permissions, residency rules and region approval before enabling the path. Keep the pseudonym mapping and key in a separate vendor-controlled store outside the diagnostics account.
3. The proposed cloud-platform owner manages bucket policy, encryption, logging and lifecycle rules. Limit ordinary reads to an incident-response role with time-limited access; audit support and exceptional administrative access. The exporter needs write access to its destination prefix. Review its effective permissions and any cross-account trust.
4. Propose 30 days of diagnostic retention from event creation. Confirm customer obligations, investigate replicas, object versions, logs and recovery copies, and test deletion behavior before claiming that period. Monitor delivery failures and reconcile source and destination counts if operations relies on this record for an investigation.

## Consequences for the assessment

The customer-isolation commitment now depends on who can read or correlate these records. The exporter, its deployment path, transfer credentials, destination account, pseudonym mapping and diagnostics readers enter the proposed scope. Customer activity can be inferred from job frequency, model versions and timing. A stable pseudonym that can be joined to a support ticket may reveal the customer. The training permission decision is unchanged at source, but any future reuse of diagnostics for training would require a separate permitted purpose and control review. A traceability claim relying on a second copy must address missing, delayed, duplicate and reordered deliveries.

**Evidence before launch.** Data governance supplies documented contract and region decisions. Engineering supplies the schema, representative allowed and rejected payloads, field filtering tests and deployment approvals. Platform supplies asset inventory, effective access for writer and reader, encryption/key policy, provider coverage and sampled access logs. Operations supplies failure alerts, reconciliation results, a retention/deletion sample and evidence that the original local trace can still be found. These are proposed controls and open requests.

## Two-minute practice

Explain one change in responsibility when the record crosses accounts. Name one linkage risk even if the payload contains only allowed fields. End with the single artifact that would most affect your launch recommendation, and explain why.
