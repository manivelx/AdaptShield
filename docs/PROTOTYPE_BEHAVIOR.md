# AdaptShield Prototype Behaviour

This document describes the current Phase 0 implementation. It is not a claim of production readiness or validated real-world detection performance.

## API surface

- `GET /health` returns service status, application name, and version.
- `POST /analyze` accepts a conversation and returns an assessment.

### Request schema

```json
{
  "conversation_id": "demo-001",
  "turns": [
    {
      "role": "user",
      "content": "Example user message",
      "trust_boundary": "user_supplied",
      "timestamp": "2026-12-03T12:00:00Z"
    }
  ]
}
```

Validation rules:

| Field | Type / constraint |
|---|---|
| `conversation_id` | String, 1–128 characters |
| `turns` | Array, 1–1,000 entries |
| `turns[].role` | One of `system`, `developer`, `user`, `assistant`, `tool` |
| `turns[].content` | String, 1–20,000 characters |
| `turns[].trust_boundary` | Optional explicit boundary: `trusted_system`, `trusted_developer`, `user_supplied`, `assistant_generated`, `tool_output`, `untrusted_external`, or `unknown` |
| `turns[].timestamp` | Optional datetime |
| Unknown request/turn fields | Rejected |

The API returns `conversation_id`, `threat_score` (0–1), `flagged`, `matched_signals`, optional `rule`, and `detection_reasoning`. A signal includes its name, fixed evidence weight, original request turn index, and an excerpt of at most 180 characters.

## Detection behaviour

1. The firewall keeps the most recent `ADAPTSHIELD_CONTEXT_WINDOW_TURNS` raw turns. Default: 12; configured values are clamped to 1–100; invalid values fall back to 12.
2. Signal turn indexes are translated back to the original request's indexes after windowing.
3. The classifier input includes legacy user turns with no boundary and explicitly `user_supplied` user turns. It also includes content explicitly marked `untrusted_external` or `tool_output`, prefixed with a boundary marker. Trusted system/developer content, assistant-generated content, and `unknown` content are excluded. Tool/retrieved content is never inferred as untrusted from its role alone.
4. The classifier is a word/character TF-IDF feature union followed by logistic regression. Its positive-class probability is clamped to 0–1 and rounded to three decimal places.
5. `ADAPTSHIELD_THREAT_THRESHOLD` defaults to 0.65. It is clamped to 0–1; invalid or non-finite values fall back to 0.65. The firewall flags when the rounded score is greater than or equal to the detector threshold and the selected window contains non-whitespace assessable content. When an explicitly trusted artifact is loaded, its embedded threshold takes precedence over `ADAPTSHIELD_THREAT_THRESHOLD`.
6. Explicit phrase signals are evaluated on the same assessable turns: legacy/user-supplied user turns and explicitly marked untrusted external/tool content. At most the first matching signal family in the configured pattern order is attached for each assessable turn. Their weights are fixed pattern metadata, not calibrated probabilities.
7. If the rounded score crosses the threshold and no explicit phrase signal was found, the detector emits `learned_attack_pattern` on the final assessable turn.
8. A pattern signal can be returned even when the score is below threshold. In that case the assessment is not flagged and no rule draft is generated.
9. If there is no non-whitespace assessable content, the detector returns score 0 and no signals; the firewall does not flag the conversation even if the configured threshold is zero.

The threshold is a decision setting, not a validated calibration result. The current model and tiny synthetic fixtures do not establish real-world precision, recall, or robustness.

## Configuration

Settings are read from environment variables when the Python module is imported:

| Variable | Default | Behaviour |
|---|---:|---|
| `ADAPTSHIELD_APP_NAME` | `AdaptShield` | FastAPI title |
| `ADAPTSHIELD_APP_VERSION` | `0.2.0` | API version |
| `ADAPTSHIELD_THREAT_THRESHOLD` | `0.65` | Default score threshold, clamped to 0–1; an explicitly trusted artifact's embedded threshold overrides it |
| `ADAPTSHIELD_CONTEXT_WINDOW_TURNS` | `12` | Most recent raw turns, clamped to 1–100 |
| `ADAPTSHIELD_TRUSTED_MODEL_PATH` | unset | Explicit opt-in path to a trusted joblib artifact |
| `ADAPTSHIELD_RULE_NAMESPACE` | `llm_firewall` | Reserved setting; not currently used by rule generation |

## Model artifact trust

The default `ThreatDetector()` constructor trains the bundled model in memory and does not read a serialized cache file.

The approved D-019 training path stores its validation-selected threshold on the candidate model artifact. The runtime uses that threshold when the artifact is explicitly trusted; the environment setting remains the default for the bundled in-memory model. The training command can save a joblib artifact:

```bash
python -m adaptshield.training.train --output ./trusted-model.joblib
```

To load an artifact in the API, set `ADAPTSHIELD_TRUSTED_MODEL_PATH` to its path before starting the process. This is an explicit trust decision by the operator. Joblib uses pickle-based deserialization and can execute code during loading. Only use artifacts produced by a trusted local training run or another independently verified source. Never point this setting at user uploads, downloaded unknown files, or arbitrary workspace artifacts.

The current implementation does not cryptographically sign artifacts or verify a provenance manifest. The environment variable is an explicit trust boundary, not a signature or malware scanner.

## Rule draft semantics

A flagged assessment may return a text rule draft. The draft begins with `DRAFT ONLY (NOT EXECUTABLE)` and asks for human review. It is a recommendation only:

- It does not block traffic.
- It does not log events.
- It does not retrain a model.
- No rule parser or enforcement integration exists.

Do not execute or enforce the draft. Any future rule engine requires a separate parser, validation, review, and enforcement design.

## Training and evaluation caveats

- The bundled training fixture contains 40 synthetic examples (20 positive and 20 negative).
- The synthetic evaluation fixture contains 20 synthetic cases (10 expected positive and 10 expected negative).
- Training accuracy is measured on the same examples used to fit the model; it is not a generalization metric.
- The synthetic evaluator constructs a fresh in-memory detector from the current bundled training data rather than reusing a potentially stale cache.
- The latest full CI push/PR runs #1145 and #1146 passed 202 tests on code head `0d6751f8035d30c3bb6d947ccf8b1ecc90f25ee8`, including CPU smoke training, synthetic evaluation, dependency audit, licence inventory, and package builds. Synthetic fixture metrics remain pipeline smoke results only.
- No approved D-019 group-aware split, frozen benchmark, cross-source evaluation, hard-negative benchmark, or calibration study exists yet. The LLMail full-corpus audit has only produced a size/scenario-only candidate assignment; it is not an approved manifest.
- Runtime input now supports explicit trust-boundary metadata for tool output and untrusted external content. The bundled 40-example fixture is still predominantly direct user-input data; this code change does not establish indirect-injection accuracy.
- A user turn without a trust-boundary field remains treated as user-supplied for backward compatibility. Callers should mark retrieved document content explicitly as `untrusted_external`, and tool responses as `tool_output`. Unknown boundaries are excluded.
- User-supplied text that quotes an attack for analysis remains a difficult conversation-level distinction; the current classifier does not yet have sufficient reviewed examples or context-aware training to guarantee correct handling.
