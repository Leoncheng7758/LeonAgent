# Google Cloud Run Job: CPU model smoke test

This is an on-demand **private job**, not an always-on service. It downloads the 398 MB Qwen2.5-Coder 0.5B model from Ollama, checks the pinned model blob, runs Ollama locally within the job on CPU, uses LeonAgent Core against a pinned public GitHub commit, and writes the smoke result, test output, and sample patch to Cloud Logging. Nothing is pushed or merged by the job. No paid model APIs or GPUs are used.

Confirm the project is linked to an **unupgraded Google Cloud Free Trial** account with active credit before deploying. Do not upgrade or enable billing to proceed if Google requires it. Cloud Run, Cloud Build, Artifact Registry and Cloud Logging have independent pricing and quotas. Run the job once, then remove the test job and its image if no longer needed. Do not delete any shared registry repository.

From an authenticated Cloud Shell, set PROJECT_ID to your trial-linked project ID and run the commands from the root of the checked-out repository.

    gcloud run jobs deploy leonagent-cpu-smoke --source ./core \
      --project "$PROJECT_ID" --region us-central1 \
      --cpu 2 --memory 4Gi --tasks 1 --max-retries 0 --task-timeout 8m
    gcloud run jobs execute leonagent-cpu-smoke \
      --project "$PROJECT_ID" --region us-central1 --wait

Check that the Execution succeeded and review its logs for the JSON with status completed, test passed, and the CPU processor indication. The model output is a synthetic smoke file only, not a real code change. To stop and clean up, delete the named job and only the images generated for it. Future work would add a private task submission mechanism and persistent artifact storage.
