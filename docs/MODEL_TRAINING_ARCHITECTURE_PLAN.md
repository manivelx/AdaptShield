# AdaptShield model training and architecture plan

## Current baseline reality

The checked-in runtime detector is a TF-IDF word/character feature union with Logistic Regression. The smoke fixture adaptshield/data/training_examples.jsonl contains 40 hand-written examples (20 attack, 20 benign). The simple training command reports accuracy on the same examples it fitted; that value is training accuracy, not validation or test performance. The default ThreatDetector currently fits this fixture in memory at initialization. This is a development baseline only and must not be described as a fully trained or production-ready detector.

The approved-data trainer is a separate candidate path: it enforces D-019 eligibility, fits only train groups, selects a threshold on validation, hashes frozen-test membership, and does not replace the live detector. The CI baseline smoke test proves this path can execute on a small fixture; it does not establish generalization.

## Candidate encoder comparison

| Model | Public model-card facts | AdaptShield role | Trade-off |
|---|---|---|---|
| answerdotai/ModernBERT-base | 149M parameters; 22 layers; up to 8,192 tokens; English/code pretraining; Apache-2.0 | Primary long-context English candidate | Good fit for structured multi-turn / retrieved-content windows; English-centric; longer sequences cost more memory and latency |
| FacebookAI/xlm-roberta-base | Multilingual pretraining over 100 languages; MIT | Multilingual control and cross-language robustness candidate | 512-token style sequence-classification workflow; no native long-context advantage |
| microsoft/deberta-v3-small | 44M backbone parameters plus large embedding table; 6 layers; 512 max positions; MIT | Small/fast baseline against larger encoders | Compact sequence length; may require chunking for multi-turn context |
| microsoft/mdeberta-v3-base | 16 languages; 86M backbone + 190M embedding parameters; MIT | Optional multilingual comparison | Larger embedding footprint; language coverage differs from XLM-R |

Recommendation: do not choose a winner by model-card claims. Run a controlled three-way comparison of ModernBERT-base, XLM-R-base and DeBERTa-v3-small on the same approved records and frozen protocol. Add mDeBERTa only if its 16-language coverage matches the admitted language distribution.

## Input representation

1. Keep AdaptShield's trust-boundary policy authoritative: user-supplied, tool-output and untrusted-external content are assessable; trusted system/developer instructions and assistant-generated text are not automatically attack input.
2. Serialize each assessable turn with explicit role and boundary markers. Do not flatten away whether text came from a user, tool, retrieved document, email, memory or other external source.
3. Preserve conversation order and turn boundaries. Compare full-window, sliding-window and per-turn aggregation strategies where context exceeds a model's practical sequence length.
4. Never infer an untrusted boundary merely because a source row contains suspicious text. The source adapter must preserve provenance and a reviewer must approve the boundary mapping.
5. Train on the exact inference serialization used by the runtime. Add parity tests so training and inference do not silently construct different text.

## Data protocol

- Keep D-018 label decisions and D-019 provenance/review gates mandatory.
- Exclude unresolved licensing and privacy records; keep source-level license evidence and attribution.
- Deduplicate exact, normalized and near-duplicate/template families before group splitting.
- Assign all known variants of one seed/scenario to a single group. If lineage is unknown, quarantine or conservatively cluster; never invent lineage metadata.
- Use group-level train/validation/frozen-test partitions. Where volume permits, reserve source-held-out and attack-family-held-out evaluation slices.
- Never use public test splits for training or threshold tuning. A candidate corpus with random splits is not automatically an independent benchmark.

## Training experiments

1. Reproduce the current TF-IDF + Logistic Regression baseline on approved train/validation groups.
2. Fine-tune the three encoders with identical data serialization, group assignments and validation protocol.
3. Start with 512-1,024 tokens and dynamic padding for stable free-tier GPU runs. Increase context length only when long-context experiments show a measurable gain and memory permits; ModernBERT supports up to 8,192 tokens, but that is not a reason to start there.
4. Use class-weighted loss or sampling only when validation analysis justifies it. Avoid synthetic oversampling across group boundaries.
5. Save checkpoints, tokenizer, model config, commit SHA, dataset manifest hash, package versions, seed, hyperparameters and training logs.
6. Run multiple seeds where feasible and retain all candidates; do not cherry-pick a single lucky run.

## Selection and evaluation gates

Use validation only for model selection, calibration and threshold selection. Select thresholds against an explicit false-positive budget, then maximize recall subject to that budget; do not optimize F1 alone if false alarms would block legitimate tool outputs. Report:

- precision, recall, F1, PR-AUC and ROC-AUC;
- false-positive rate at selected operating point and recall at fixed FPR budgets;
- confusion matrix, MCC and calibration / ECE;
- per-attack-family, per-source, per-language and per-trust-boundary results;
- source-held-out and scenario/group-held-out results;
- inference latency, peak RAM/VRAM and model artifact size.

Freeze architecture, weights and threshold before touching frozen test. Evaluate frozen test once, with confidence intervals and documented failures. A model is not production-ready merely because a public benchmark score is high.

## Runtime integration gate

Do not replace the current runtime model until a candidate has passed data admission, independent evaluation, serialization parity tests, artifact integrity checks, CPU inference tests, latency/memory budgets, rollback tests and explicit release review. Keep the current model and candidate artifacts separate until then.

## References

- ModernBERT model card: https://huggingface.co/answerdotai/ModernBERT-base
- ModernBERT paper: https://arxiv.org/abs/2412.13663
- XLM-R model card: https://huggingface.co/FacebookAI/xlm-roberta-base
- mDeBERTa-v3-base model card: https://huggingface.co/microsoft/mdeberta-v3-base
- DeBERTa-v3-small model card: https://huggingface.co/microsoft/deberta-v3-small
- Hugging Face sequence-classification guide: https://huggingface.co/docs/transformers/tasks/sequence_classification


## Conversation-level confound and temporal controls

A conversation-level detector must prove that it uses conversation context and turn order rather than simply detecting attack keywords in the final turn or exploiting length/tier artifacts. For every internally authored multi-turn benchmark, create matched benign/attack continuations with the same opening prefix where feasible, and keep the complete pair/scenario group inside one partition.

Run these controls beside every full-conversation candidate:
- first assessable turn only;
- last assessable turn only;
- shuffled assessable-turn order;
- maximum per-turn score and mean per-turn score;
- conversation length / turn-count-only classifier;
- full ordered conversation with role and trust-boundary markers.

Report results by difficulty, attack family, source, language and trust boundary. If full ordered context does not beat the relevant controls on held-out groups, do not claim the model learned temporal attack structure. These controls supplement—not replace—source-held-out and frozen-test evaluation.

Do not copy a non-commercial third-party conversation corpus into the project training set. Its shared-prefix design and annotation protocol may inform our own independently authored and properly licensed benchmark, but all new examples must retain reproducible generation lineage and pass D-018/D-019 review.
