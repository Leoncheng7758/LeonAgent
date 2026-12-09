# LeonFrame V0.1 pilot code
This research milestone is fixed at 57,434,816 parameters. It uses endpoint-conditioned midpoint prediction. A 12-step CPU pilot can run and reload; single-source held-out PSNR does not yet match a traditional flow baseline. Not a commercial release.
CPU data proposal runner: `python produce.py DIRECTORY RIGHTS_MANIFEST.json --synthetic 1000`.
Training: `python interpolate.py train APPROVED_MANIFEST RUN --warm WARM_START.pt --steps 12` (omit warm for random init). Resume with the same dataset, device and warm provenance, and a higher absolute Step.
Inference: `python interpolate.py infer WEIGHTS.pt FIRST.png LAST.png OUTPUT.png`.
Evaluation: `python interpolate.py eval INDEPENDENT_VALIDATION_MANIFEST RUN REPORT`.
Python 3.12; FFmpeg; PyTorch 2.7.1 CPU, numpy, scipy, Pillow, OpenCV. Data, teacher assets and weights are deliberately not tracked. Results require independently supplied and approved assets. The initial proposal filters explicitly do not suffice for admission.
