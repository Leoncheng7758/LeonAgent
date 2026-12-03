#!/usr/bin/env bash
# Deploy one CPU Cloud Run batch job in a confirmed, unupgraded trial project.
set -Eeuo pipefail
umask 077
revision=0f9e4e5dbffed02962155232d202a78bc5886944
project="${1:-}"
mode="${2:---check}"
region=us-central1

if [[ ! "$project" =~ ^[a-z][a-z0-9-]{4,28}[a-z0-9]$ ]] ||
   [[ "$mode" != --check && "$mode" != --deploy-confirmed-trial ]] ||
   (( $# > 2 )); then
  printf 'Usage: bash deploy-cloud-shell.sh PROJECT_ID [--check|--deploy-confirmed-trial]\n' >&2
  exit 2
fi
command -v gcloud >/dev/null || { echo 'Run in your signed-in Google Cloud Shell.' >&2; exit 1; }
export CLOUDSDK_CORE_DISABLE_PROMPTS=1
active="$(gcloud auth list --filter=status:ACTIVE --format='value(account)')"
[[ "$active" =~ ^[^[:space:]@]+@[^[:space:]@]+$ && "$active" != *.gserviceaccount.com ]] || { echo 'Exactly one Google Cloud CLI account must be active.' >&2; exit 1; }
number="$(gcloud projects describe "$project" --format='value(projectNumber)')"
[[ "$number" =~ ^[0-9]+$ ]] || { echo 'Cannot verify the target Google Cloud project.' >&2; exit 1; }
billing="$(gcloud billing projects describe "$project" --format='value(billingEnabled)')"
[[ "$billing" == True || "$billing" == true ]] || {
  echo 'Billing is not linked or available; stopping without modifying it.' >&2; exit 1;
}
printf 'Project %s verified. Billing is linked; these CLI checks cannot detect trial vs paid account.\n' "$project"
if [[ "$mode" == --check ]]; then
  echo 'Read-only check complete. Nothing was deployed. Verify unupgraded Free Trial in Billing before using the deploy flag.'
  exit 0
fi
command -v git >/dev/null
command -v od >/dev/null
suffix="$(od -An -N4 -tx4 /dev/urandom | tr -d ' \n')"
[[ "$suffix" =~ ^[a-f0-9]{8}$ ]] || exit 1
job="leonagent-colab-$suffix"
job_id=first-smoke
sa_name="leonagent-$suffix"
sa="$sa_name@$project.iam.gserviceaccount.com"
bucket="leonagent-$number-$suffix"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
trap 'printf "\nDeployment stopped. Look for resources named %s, gs://%s and %s in %s before retrying. No billing settings were modified.\n" "$job" "$bucket" "$sa_name" "$project" >&2' ERR
git clone --quiet --no-checkout https://github.com/Leoncheng7758/LeonAgent.git "$work/repo"
git -C "$work/repo" checkout --quiet --detach "$revision"
[[ "$(git -C "$work/repo" rev-parse HEAD)" == "$revision" ]]
cat >"$work/lifecycle.json" <<'JSON'
{"rule":[{"action":{"type":"Delete"},"condition":{"age":2}}]}
JSON

# Intentionally no billing, quota-upgrade, GPU, schedule, or project-wide IAM changes.
gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com storage.googleapis.com iam.googleapis.com --project="$project"
gcloud iam service-accounts create "$sa_name" --display-name='LeonAgent isolated smoke runner' --project="$project"
gcloud storage buckets create "gs://$bucket" --project="$project" --location="$region" \
  --uniform-bucket-level-access --public-access-prevention --soft-delete-duration=0s \
  --lifecycle-file="$work/lifecycle.json"
gcloud storage buckets add-iam-policy-binding "gs://$bucket" \
  --member="serviceAccount:$sa" --role=roles/storage.objectViewer --project="$project"
gcloud storage buckets add-iam-policy-binding "gs://$bucket" \
  --member="serviceAccount:$sa" --role=roles/storage.objectCreator --project="$project"
# The active user imports the Notebook manually. Bucket-only access, no stored keys.
gcloud storage buckets add-iam-policy-binding "gs://$bucket" \
  --member="user:$active" --role=roles/storage.objectViewer --project="$project"
gcloud storage buckets add-iam-policy-binding "gs://$bucket" \
  --member="user:$active" --role=roles/storage.objectCreator --project="$project"

gcloud run jobs deploy "$job" --project="$project" --region="$region" \
  --source="$work/repo/core" --service-account="$sa" \
  --set-env-vars="LEON_BUCKET=$bucket,LEON_JOB=$job_id" \
  --cpu=1 --memory=1Gi --tasks=1 --max-retries=0 --task-timeout=4m
gcloud run jobs execute "$job" --project="$project" --region="$region" --wait
gcloud storage ls "gs://$bucket/leonagent/$job_id/request.json" --project="$project"
printf '\nDEPLOYED: %s\nPROJECT_ID=%s\nBUCKET=%s\nJOB_ID=%s\n' "$job" "$project" "$bucket" "$job_id"
printf 'Next: open inference.ipynb in an interactive free Colab GPU session. After it uploads proposal.json:\n'
printf 'gcloud run jobs execute %s --project=%s --region=%s --update-env-vars=LEON_STAGE=apply --wait\n' "$job" "$project" "$region"
