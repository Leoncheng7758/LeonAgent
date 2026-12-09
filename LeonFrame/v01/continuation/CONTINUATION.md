# CPU continuity audit

Use the V0.1 PyTorch environment with PyTorch, NumPy, Pillow, SciPy and OpenCV. Run from an isolated private data workspace, with the V0.1 source directory on `PYTHONPATH`. Never commit the local input frames, output caches, or checkpoints. The workspace `resume/` contains the authenticated Step 8 baseline split weight and optimizer, and its checkpoint metadata. Inputs `old/`, `clock/`, `flip/` are the previously admitted data packs; provenance and file SHA-256 are required at each load. The historical run is reproducible with:

```
python /path/to/cpu_resume.py train
python /path/to/cpu_resume.py eval
python /path/to/increment.py
python /path/to/cpu_resume.py eval result20.json
python /path/to/export.py
```

`newbatch/` contains the manually admitted continuation groups; keep earlier dataset identities, source splits and manifest digests as is. Both evaluations use the same source-stratified 15 immutable windows within this run (first, median and last by timestamp). For Step 20 the exported weight state and the separately exported optimizer/RNG/cursor can be read with `torch.load(..., weights_only=True)`; verify both exported SHA-256 values against the release ledger before restoring. Training used actual AdamW updates with FP32, two tiles per microbatch, eight microbatches per original 256px crop, one pass, no KD.

`film_cpu_audit.py` tests authenticated FILM v1 in a separate TensorFlow CPU process. It stores research-only predictions in its own cache and must not contribute those files to training. It requires the official versioned archive and matching SHA-256. A passing numerical/visual result is not a license clearance.
