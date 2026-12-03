# Lean cloud split: Google Cloud + interactive Colab GPU

GitHub holds the source. Google Cloud Run Jobs builds and runs Core in a CPU container. Google Cloud Storage holds a private request, model proposal, and execution results. Colab is only the interactive GPU inference client. It does not run a public endpoint, listen for queued jobs, or keep the runtime alive by circumventing Colab session controls. If no free GPU is assigned, stop and leave the Cloud Run job idle.

## Google Cloud setup

Use an unupgraded Google Cloud Free Trial project with active credit. Do not upgrade, add payment, or use a Cloud Run GPU. The following builds a container and may use trial credits; don't run if the billing account or credit coverage is unknown.

From an authenticated Cloud Shell, clone this branch and checkout its desired full commit. Create a dedicated private regional Cloud Storage bucket and a dedicated Cloud Run execution service account, both in the intended trial project. Use uniform bucket-level access and public access prevention. On that bucket only, give the runtime service account Object Viewer and Object Creator. Give the Google account operating the interactive Colab notebook the same bucket-scoped permissions. Keep any keys out of Git and Colab source; the job uses its attached service identity and the notebook uses interactive Google authentication. Keep bucket contents private and expire test objects promptly.

Set PROJECT_ID, BUCKET (bucket name without gs://), and JOB_SA (dedicated service-account email). From the checkout root:

    gcloud run jobs deploy leonagent-colab-smoke --source ./core \
      --project "$PROJECT_ID" --region us-central1 --service-account "$JOB_SA" \
      --set-env-vars "LEON_BUCKET=$BUCKET,LEON_JOB=first-smoke" \
      --cpu 1 --memory 1Gi --tasks 1 --max-retries 0 --task-timeout 4m

    gcloud run jobs execute leonagent-colab-smoke --project "$PROJECT_ID" \
      --region us-central1 --update-env-vars LEON_STAGE=prepare --wait

Open inference.ipynb in Colab. Select a GPU runtime and explicitly run the notebook. Set PROJECT_ID, BUCKET and JOB_ID before running. Do not keep a free runtime alive artificially. If needed, install the official Python google-cloud-storage package and a zstd command in the notebook runtime before running the inference cell. Once the notebook reports that it uploaded proposal.json:

    gcloud run jobs execute leonagent-colab-smoke --project "$PROJECT_ID" \
      --region us-central1 --update-env-vars LEON_STAGE=apply --wait
    gcloud storage ls "gs://$BUCKET/leonagent/first-smoke/"

Expected: request.json, proposal.json, changes.patch, test.log, result.json. Use a new LEON_JOB value on both stages and JOB_ID in Colab for each new execution; objects cannot be overwritten. The first test is limited to a synthetic text file on a pinned commit. Cloud Run validates the exact request checksum and file allowlist before invoking Core. It runs only fixed validation commands, not instructions or shell commands from the model. Changes are returned as a patch; the target repository is not pushed or merged by the job. Delete dedicated test resources and unused build artifacts after verification if no longer needed.

## Pull source to your computer later

    git fetch origin
    git switch --track origin/deploy/colab-gcp-v1

On an existing local tracking branch use git pull --ff-only. The remote branch and a deployed revision are distinct; deploy a new revision explicitly to update the Cloud Run job.
