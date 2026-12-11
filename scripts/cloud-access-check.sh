#!/usr/bin/env bash
# Read-only check. Run after the operator has uploaded both synthetic markers.
set -eu
if [[ $# != 3 || -z $1 || -z $2 || -z $3 || $2 == "$3" ]]; then
  echo "Usage: $0 PROJECT RAW_BUCKET APPROVED_BUCKET" >&2
  exit 2
fi
project=$1
raw_bucket=$2
approved_bucket=$3
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
export LC_ALL=C CLOUDSDK_CORE_DISABLE_PROMPTS=1
check() {
  local identity=$1 label=$2 expected=$3 bucket marker principal attempt actual
  case "$label" in
    raw) bucket=$raw_bucket; marker=lab-raw-v1 ;;
    approved) bucket=$approved_bucket; marker=lab-approved-v1 ;;
  esac
  principal="${identity}@${project}.iam.gserviceaccount.com"
  # Separately verify impersonation; inability to mint a token is inconclusive.
  if ! gcloud auth print-access-token --project="$project" \
       --impersonate-service-account="$principal" > /dev/null 2>"$scratch/error"; then
    echo "$identity: impersonation failed; unable to evaluate the bucket policy" >&2
    return 1
  fi
  for attempt in 1 2 3; do
    if gcloud storage cat "gs://$bucket/sample.txt" --project="$project" \
        --impersonate-service-account="$principal" >"$scratch/object" 2>"$scratch/error"; then
      printf '%s\n' "$marker" > "$scratch/expected"
      if ! cmp -s "$scratch/object" "$scratch/expected"; then
        echo "$identity $label: unexpected object contents; check the target" >&2
        return 1
      fi
      actual=allowed
    elif grep -Eiq '(^|[^0-9])403([^0-9]|$)|permission.denied|does not have' "$scratch/error" &&
         grep -Fq 'storage.objects.get' "$scratch/error"; then
      actual=denied
    else
      echo "$identity $label: unclassified read error; no IAM conclusion" >&2
      return 1
    fi
    if [[ $actual == "$expected" ]]; then
      printf '%s\t%s\t%s\t%s\t%s\n' "$(date -u +%FT%TZ)" "$identity" "$label" "$expected" "$actual"
      return 0
    fi
    [[ $attempt == 3 ]] || sleep 10
  done
  echo "$identity $label: expected $expected, observed $actual after three attempts" >&2
  return 1
}
printf 'utc\tidentity\tbucket\texpected\tobserved\n'
# Verify both exact objects before interpreting an authorization denial.
check inference-reader raw allowed
check training-reader approved allowed
check inference-reader approved denied
check training-reader raw denied
check no-grant-reader raw denied
check no-grant-reader approved denied
