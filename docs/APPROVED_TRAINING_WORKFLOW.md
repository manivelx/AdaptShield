# Approved Dataset Training Workflow

This workflow creates a candidate model from AdaptShield D-019 records. It does not replace the live detector or change the default model.

## Admission requirements

Every supplied record must pass the schema's training eligibility gate:

- D-018 label is attack or benign;
- label review is approved under a recorded policy version;
- privacy review is approved;
- licence review is approved or explicitly not applicable for an internal source;
- generation provenance is reproducible;
- every turn has an explicit, known trust boundary.

The complete dataset must have unique sample IDs, valid parent/seed lineage, complete group assignments, and train, validation, and frozen-test groups. Exact/normalised duplicate text is rejected across the dataset.

## Training and evaluation separation

- The classifier is fitted using train groups only.
- Threshold selection and reported tuning metrics use validation groups only.
- The frozen-test partition is integrity-hashed and counted, but its text is never passed to the model and no test metrics are computed by this command.
- The selected threshold and validation metrics are recorded in a sidecar manifest and embedded on the candidate model. The runtime honors this threshold only when that artifact is explicitly trusted.
- The model artifact and metadata are candidate outputs. The running detector is not modified.

## Run

After preparing a D-019 JSONL file and a validated group split manifest:

    python -m adaptshield.training.train_approved \
      --data path/to/approved_samples.jsonl \
      --manifest path/to/split_manifest.json \
      --output path/to/adaptshield-candidate.joblib

The command writes a .manifest.json sidecar unless --metadata is supplied. Keep both files together. Verify the artifact SHA-256 before moving it to a trusted deployment location.

## Current limitation

No external dataset is currently admitted. The 3nesdeniz Boundary Pairs candidate has a 960-row train+validation human-review worksheet exporter; all records still require D-018 label/trust-boundary review and separate privacy/licence approval. Its 240-row source-test split remains excluded from annotation and model/threshold tuning. LLMail's 461,640-row aggregate audit is complete, but its candidate team split is not a D-019 manifest and no LLMail rows are training-approved. S-Labs remains supplemental-only and requires full D-018 review and split repair; the Turkish, Mirza Akhi, Bordair, and other sources remain candidate-only or on hold. The existing 40-row synthetic fixture remains a smoke-test source, not a defensible project training corpus. Consequently, this command is ready for approved data but does not claim a newly trained production-quality model today.
