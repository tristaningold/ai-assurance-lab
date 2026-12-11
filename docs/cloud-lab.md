# Verify a storage access boundary in Google Cloud

**Question.** Can the training reader retrieve a manually approved synthetic object while a restricted raw object stays unreadable to that same identity? This optional exercise uses real cloud IAM. The local Python service, its fictional contract decisions and its mock training run remain separate systems.

## Before creating resources

Obtain the designated dedicated learning project, approved region, spending allowance, approved operator identity, permission to create and remove the resources below, and a teardown window. Use an existing billing-enabled project. Check any organization policies, inherited project/folder roles, resource name collisions and active actors before proceeding. A budget alert provides notification; spend can exceed its threshold. The runbook does not create a project, billing association, budget, or organization-level grant. Set and verify the approved budget alert in Cloud Billing.

Install Terraform and the Google Cloud CLI. Check the CLI and Application Default Credentials authenticate the intended operator to the approved project. The CLI executes the read tests and Terraform uses ADC. For a human operator, `gcloud auth login` and `gcloud auth application-default login` are distinct sign-ins. Use the approved account for each and keep credentials local. The project needs Cloud Storage, IAM and IAM Service Account Credentials APIs enabled. Verify the operator can manage the lab buckets, service accounts, resource-level IAM grants and synthetic objects. Check API and permission prerequisites with the project owner. [Google Terraform setup](https://docs.cloud.google.com/docs/terraform/create-vm-instance) · [Bucket IAM](https://docs.cloud.google.com/storage/docs/access-control/using-iam-permissions) · [Keyless impersonation](https://docs.cloud.google.com/iam/docs/service-account-impersonation)

## Review the intended change

| Count | Managed by Terraform | Constraints |
| --- | --- | --- |
| 2 | Regional Standard storage buckets | Uniform bucket-level access, public access prevention, no force destroy, zero soft-delete retention for these disposable synthetic samples. |
| 3 | Dedicated software identities | inference-reader, training-reader and no-grant-reader. No keys. |
| 2 | Bucket-level object viewer grants | Inference reader on raw; training reader on approved. Each grant adds a member. |
| 3 | Service-account-level token creator grants | Only the designated operator, on the three lab readers. No project-wide grant. |

The operator uploads two synthetic markers manually. Those uploads demonstrate a storage boundary; the lab does not automatically copy eligible records between the application and cloud.

From the repository root, enter actual approved values privately. `TF_VAR_project_id`, `TF_VAR_region`, `TF_VAR_raw_bucket`, `TF_VAR_approved_bucket` and `TF_VAR_operator_member` must all be exported. Bucket names must be globally unique; use distinct names for the two samples. The operator member is the approved `user:...` or `serviceAccount:...` identity. Keep names and saved plans in the ignored `cloud-private/` directory. Confirm any organizational retention requirement permits disabling soft delete for the new lab buckets. [Soft delete behavior](https://docs.cloud.google.com/storage/docs/soft-delete)

```sh
mkdir -p cloud-private
chmod 700 cloud-private
umask 077
terraform -version
gcloud version
terraform -chdir=infra/gcp fmt -check
terraform -chdir=infra/gcp init
terraform -chdir=infra/gcp validate
terraform -chdir=infra/gcp plan -out=../../cloud-private/lab.tfplan
terraform -chdir=infra/gcp show ../../cloud-private/lab.tfplan
```

Check for exactly the ten listed additions in a fresh, empty lab state, in the approved project and region. Stop on an unexpected update, deletion, import, grant or replacement. Apply only a reviewed plan with approved cloud and spending access. Local Terraform state and plan files can contain identifiers and access details.

```sh
terraform -chdir=infra/gcp apply ../../cloud-private/lab.tfplan
printf 'lab-raw-v1\n' > cloud-private/raw.txt
printf 'lab-approved-v1\n' > cloud-private/approved.txt
gcloud storage cp cloud-private/raw.txt "gs://${TF_VAR_raw_bucket}/sample.txt" --project="$TF_VAR_project_id"
gcloud storage cp cloud-private/approved.txt "gs://${TF_VAR_approved_bucket}/sample.txt" --project="$TF_VAR_project_id"
scripts/cloud-access-check.sh "$TF_VAR_project_id" "$TF_VAR_raw_bucket" "$TF_VAR_approved_bucket" > cloud-private/read-matrix.tsv
```

A successful script exit verifies all six reads. It uses `gcloud storage cat` with explicit project and impersonation flags. The two allowed readers must return the expected contents before denied reads count. Impersonation failure, missing object, and generic CLI errors are inconclusive. A denial must identify the missing `storage.objects.get` permission. The checker repeats an unexpected permission outcome twice with a ten-second wait. If IAM is still propagating, record the inconclusive run and retry later with the same reviewed configuration. Keep broad operator permissions out of the reader tests. The output shows role labels, logical bucket labels, UTC times and outcomes. Always inspect the exit status; an incomplete TSV is not a passing run.

## Remove the lab and preserve evidence

Remove only the two synthetic markers; no recursive delete is needed. Inspect the destruction plan against the same dedicated project and ten named lab resources.

```sh
gcloud storage rm "gs://${TF_VAR_raw_bucket}/sample.txt" "gs://${TF_VAR_approved_bucket}/sample.txt" --project="$TF_VAR_project_id"
terraform -chdir=infra/gcp plan -destroy -out=../../cloud-private/teardown.tfplan
terraform -chdir=infra/gcp show ../../cloud-private/teardown.tfplan
terraform -chdir=infra/gcp apply ../../cloud-private/teardown.tfplan
terraform -chdir=infra/gcp state list
gcloud storage buckets list --project="$TF_VAR_project_id"
gcloud iam service-accounts list --project="$TF_VAR_project_id"
```

An empty Terraform state and absence of both buckets and all three reader accounts from the active project listings are separate teardown checks. Inspect remaining project resources and later billing. Service-account deletion may have a recovery period. Keep real outputs private. Update [the evidence record](../evidence/08-cloud-access.md) with tested revision, tool versions, UTC observation times, sanitized matrix, exceptions and teardown status. Update the control matrix with an observed status only after the identity-specific tests actually pass.
