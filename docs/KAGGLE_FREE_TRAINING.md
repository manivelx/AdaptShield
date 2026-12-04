# Free-tier Kaggle training workflow

## Platform decision

- Primary: Kaggle Notebooks, free tier.
- Backup: Google Colab Free.
- Do not purchase GPU quota or upgrade a subscription for this workflow.
- Use Kaggle with **Accelerator = None** for the first approved scikit-learn baseline. This conserves free GPU quota; TF-IDF + Logistic Regression does not benefit from a GPU.

## Current gate

The boundary-pairs candidate audit is complete (1,200 rows, 600 pairs, 50 scenarios; zero scenario leakage and zero normalized duplicate groups). This is a structural audit only. The source rows have not passed complete D-018 human label review, trust-boundary mapping, privacy review, reproducible generation/lineage checks, and licence review. They are **not training data**.

Do not use upstream binary labels as AdaptShield labels. Do not fill review/provenance fields with invented values. Do not upload the audit CSV as if it were approved data.

## Approved input contract

Attach a private Kaggle Dataset with:

- `approved.jsonl`: one complete D-019 `DatasetSample` JSON object per line.
- `split_manifest.json`: a complete D-019 `DatasetSplitManifest` JSON object.

Every sample must pass `eligible_for_training`; every group must be assigned exactly once; train, validation and frozen-test groups must be present. The existing approved trainer validates these constraints and refuses ineligible records or duplicate normalized content.

## Run

1. Open `notebooks/kaggle_free_training.ipynb` on the `feat/kaggle-free-training` branch.
2. In Kaggle, select **Accelerator: None** for this first baseline and enable Internet only if required to clone the public GitHub repository.
3. Attach the private approved-data Kaggle Dataset. The notebook discovers a single attached dataset containing both required files; if multiple approved datasets are attached, set `DATA_DIR` explicitly.
4. Run all cells.
5. Download the candidate joblib, model manifest and Kaggle run manifest from notebook outputs.
6. Keep the artifact as a candidate. Do not replace the runtime model until the frozen-test evaluation and review gates pass.

## Evaluation policy

The current approved trainer fits on train groups and selects the threshold on validation groups. It deliberately does not evaluate frozen-test records. Do not tune against frozen test. After architecture and threshold are locked, run one separate frozen-test evaluation and record precision, recall, F1, confusion matrix, false-positive rate, false-negative rate, per-family results and cross-source results where supported. The default validation threshold policy enforces a 5% false-positive-rate ceiling and maximizes recall within that constraint.

## Transformer/GPU stage

A GPU notebook is a separate later increment. First establish approved data volume, class balance, family coverage, group isolation and baseline results. Then compare an appropriate pretrained encoder against the baseline using the same approved train/validation/frozen-test protocol. A free GPU session is opportunistic and can disconnect; save checkpoints and run metadata to durable Kaggle output or a private dataset. Never claim that GPU use itself improves detection quality.

## Safety and reproducibility

- Never upload credentials, API tokens, private user conversations or unreviewed data.
- Keep Kaggle datasets private unless redistribution rights are explicitly approved.
- Pin the repository commit and dataset manifest hashes for every run.
- Treat joblib artifacts as executable pickle data; load only artifacts produced by a trusted, verified run.
- Kaggle/Colab free GPU availability and quotas are variable; no runtime or accelerator is guaranteed.
- The notebook does not publish a release, update the live model, or merge any pull request.
