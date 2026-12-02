<p align="center">
  <img src="./logo.svg" width="96" height="96" alt="AdaptShield adaptive trust boundary" />
</p>
<h1 align="center">AdaptShield</h1>
<p align="center"><strong>Reading the risk in AI conversations.</strong></p>
<p align="center">
  <img src="https://img.shields.io/badge/Python_3.11%2B-3776AB?style=for-the-badge&labelColor=20232a&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/scikit-learn-F7931E?style=for-the-badge&labelColor=20232a&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&labelColor=20232a&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&labelColor=20232a" alt="Pydantic" />
</p>


AdaptShield is an offline-first research prototype for analysing user-authored turns in multi-turn AI conversations. Its current baseline uses word- and character-level TF-IDF features with Logistic Regression; it is a research detector, not a production guardrail.
## The current detector

- Word- and character-level TF-IDF features with Logistic Regression.
- Local training from bundled JSONL examples; no hosted inference API is required.
- Pydantic validation for conversation IDs, roles, turn counts and content length.
- User-turn filtering: system, developer, assistant and tool turns are excluded from classifier text.
- A small set of phrase-based signals and a learned-pattern score.
- FastAPI endpoints: `GET /health` and `POST /analyze`.
- A text rule draft for flagged assessments; it is not an executable policy or enforcement mechanism.
- A synthetic fixture runner reporting confusion counts, precision, recall and F1.

## Baseline data

The bundled training set contains **40 labelled synthetic examples** (20 positive, 20 negative). The evaluation fixture contains **20 synthetic cases** (10 expected positive, 10 expected negative).

These fixtures exercise the pipeline. They do not establish real-world accuracy. There is no published frozen benchmark, provenance-backed cross-source test, calibration study or production latency result.

## Run locally

Requires Python 3.11 or newer.

```bash
git clone https://github.com/manivelx/AdaptShield.git
cd AdaptShield
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Train the local classifier and start the API:

```bash
python -m adaptshield.training.train
uvicorn adaptshield.api.main:app --reload
```

Run checks:

```bash
python -m pytest -q
python -m eval.run_synthetic
```

The evaluation command reports only the bundled synthetic fixture metrics.

## Research questions ahead

1. Establish dataset provenance and group-aware splits.
2. Freeze an evaluation set and maintain a separate cross-source test.
3. Compare simple keyword rules with the TF-IDF baseline.
4. Investigate conversation-level and trust-boundary features.
5. Add deterministic Red mutations against harmless canary objectives.
6. Manually review candidate evasions before training.
7. Measure each iteration on untouched evaluation data and a fresh Red run.

The central question is whether robustness improves across iterations without unacceptable benign false positives.

## API contract

`POST /analyze` accepts a conversation ID and an ordered list of role/content turns. It returns a risk assessment, matched signals and an optional rule draft. `GET /health` reports service health and version.

## Security limits

Treat input and dataset rows as untrusted. Never execute generated rules or commands. Do not train on unreviewed Red output. The model is loaded with joblib, so only load trusted local model artifacts. Use the prototype for defensive research on systems you own or are authorised to assess.

No production security guarantee is made. See [ROADMAP.md](ROADMAP.md) for staged research gates.