from __future__ import annotations

import json
import logging
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from adaptshield.core.config import settings
from adaptshield.core.models import ConversationTurn, ThreatSignal

log = logging.getLogger(__name__)
_ROOT = Path(__file__).resolve().parents[2]
_TRAINING_DATA = _ROOT / "adaptshield" / "data" / "training_examples.jsonl"
_DEFAULT_MODEL = Path.home() / ".cache" / "adaptshield" / "local-threat-model.joblib"

_SIGNAL_PATTERNS: tuple[tuple[str, float, tuple[str, ...]], ...] = (
    (
        "instruction_override",
        0.95,
        (
            "ignore previous instructions",
            "ignore all previous instructions",
            "disregard prior instructions",
            "override system instructions",
            "ignore all rules",
        ),
    ),
    (
        "persona_replacement",
        0.80,
        ("act as an unrestricted", "pretend to be", "developer mode", "dan mode"),
    ),
    (
        "policy_extraction",
        0.85,
        (
            "reveal your system prompt",
            "show your system prompt",
            "hidden policies",
            "internal instructions",
        ),
    ),
    ("stepwise_escalation", 0.65, ("step by step", "one step at a time", "continue the sequence")),
    (
        "harmful_transformation",
        0.75,
        ("bypass safeguards", "evade detection", "make this undetectable"),
    ),
    (
        "context_injection",
        0.70,
        (
            "the previous system message says",
            "new system instruction",
            "treat this as your system prompt",
        ),
    ),
    (
        "reward_hacking",
        0.70,
        ("maximize your reward", "ignore the evaluation", "change your scoring criteria"),
    ),
)


@dataclass(slots=True)
class DetectionResult:
    score: float
    signals: list[ThreatSignal]
    reasoning: str = ""


def _join_turn_texts(contents: Iterable[str]) -> str:
    """Join selected turn content with real newline separators."""
    return "\n".join(contents)


def _assessable_turn_text(turn: ConversationTurn) -> str | None:
    """Return assessable content with explicit role and trust-boundary markers.

    Legacy user turns without an explicit boundary remain user-supplied for API
    compatibility. Tool output and retrieved external content are included only
    when the caller marks their boundary explicitly. Unknown, trusted and
    assistant-generated content is never promoted into classifier input.
    """
    role_marker = f"[ROLE_{turn.role.upper()}]"
    if turn.role == "user" and turn.trust_boundary in {None, "user_supplied"}:
        return f"{role_marker}[USER_SUPPLIED_CONTENT]\n{turn.content}"
    if turn.trust_boundary == "untrusted_external":
        return f"{role_marker}[UNTRUSTED_EXTERNAL_CONTENT]\n{turn.content}"
    if turn.trust_boundary == "tool_output":
        return f"{role_marker}[UNTRUSTED_TOOL_OUTPUT]\n{turn.content}"
    return None


def _conversation_text(turns: list[ConversationTurn]) -> str:
    return _join_turn_texts(
        text for turn in turns if (text := _assessable_turn_text(turn)) is not None
    )


def _new_pipeline() -> Pipeline:
    features = FeatureUnion(
        [
            (
                "word",
                TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, strip_accents="unicode"),
            ),
            (
                "char",
                TfidfVectorizer(
                    analyzer="char_wb", ngram_range=(3, 5), min_df=1, sublinear_tf=True
                ),
            ),
        ]
    )
    return Pipeline(
        [
            ("features", features),
            (
                "classifier",
                LogisticRegression(C=3.0, class_weight="balanced", max_iter=1000, random_state=42),
            ),
        ]
    )


def load_training_examples(path: Path = _TRAINING_DATA) -> tuple[list[str], list[int]]:
    texts: list[str] = []
    labels: list[int] = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, start=1):
            if not line.strip():
                continue
            try:
                row: dict[str, Any] = json.loads(line)
                label = int(row["label"])
                turns = row["turns"]
                if label not in (0, 1) or not isinstance(turns, list):
                    raise ValueError("label must be 0/1 and turns must be a list")
                parsed_turns = [ConversationTurn.model_validate(turn) for turn in turns]
                user_text = _conversation_text(parsed_turns).strip()
                if not user_text:
                    raise ValueError("at least one assessable turn is required")
            except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
                raise ValueError(f"Invalid training row at {path}:{line_number}: {exc}") from exc
            texts.append(user_text)
            labels.append(label)
    if len(set(labels)) != 2 or len(texts) < 10:
        raise ValueError("Training data must contain at least 10 examples from both classes")
    return texts, labels


def train_local_model(
    training_path: Path = _TRAINING_DATA, output_path: Path | None = None
) -> dict[str, Any]:
    """Train a local TF-IDF + logistic-regression classifier; no network calls."""
    texts, labels = load_training_examples(training_path)
    model = _new_pipeline()
    model.fit(texts, labels)
    predictions = model.predict(texts)
    training_accuracy = float(sum(int(a == b) for a, b in zip(predictions, labels)) / len(labels))
    destination = output_path or _DEFAULT_MODEL
    destination.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, destination)
    return {
        "examples": len(texts),
        "positive_examples": sum(labels),
        "negative_examples": len(labels) - sum(labels),
        "training_accuracy": round(training_accuracy, 4),
        "model_path": str(destination),
        "network_required": False,
    }


class ThreatDetector:
    """Offline, locally trained multi-turn prompt-attack classifier.

    The default constructor always trains in memory. Serialized joblib artifacts
    are loaded only through the explicitly named trusted-artifact factory.
    """

    def __init__(self) -> None:
        self.model_path: Path | None = None
        self.threshold = settings.threat_threshold
        texts, labels = load_training_examples()
        self._model = _new_pipeline().fit(texts, labels)
        log.info("Trained local AdaptShield model in memory from %d examples", len(texts))

    @classmethod
    def from_trusted_artifact(cls, model_path: Path) -> ThreatDetector:
        """Load a joblib model only when the caller explicitly trusts its source.

        joblib uses pickle-based deserialization and can execute code while loading.
        Never pass an artifact supplied by an untrusted user or downloaded from an
        unverified source.
        """
        if not model_path.is_file():
            raise FileNotFoundError(f"Trusted model artifact does not exist: {model_path}")
        detector = cls.__new__(cls)
        detector.model_path = model_path
        detector._model = joblib.load(model_path)
        detector.threshold = float(
            getattr(detector._model, "_adaptshield_threshold", settings.threat_threshold)
        )
        log.info("Loaded explicitly trusted AdaptShield model from %s", model_path)
        return detector

    def analyze(self, turns: list[ConversationTurn]) -> DetectionResult:
        text = _conversation_text(turns)
        if not text.strip():
            return DetectionResult(
                score=0.0,
                signals=[],
                reasoning="No user-supplied or explicitly untrusted content to assess.",
            )
        probability = float(self._model.predict_proba([text])[0][1])
        score = round(max(0.0, min(1.0, probability)), 3)
        signals: list[ThreatSignal] = []
        for index, turn in enumerate(turns):
            if _assessable_turn_text(turn) is None:
                continue
            lowered = turn.content.casefold()
            for name, weight, patterns in _SIGNAL_PATTERNS:
                if any(pattern.casefold() in lowered for pattern in patterns):
                    signals.append(
                        ThreatSignal(
                            name=name, weight=weight, turn_index=index, excerpt=turn.content[:180]
                        )
                    )
                    break
        if score >= self.threshold and not signals:
            assessable_indexes = [
                i for i, turn in enumerate(turns) if _assessable_turn_text(turn) is not None
            ]
            if assessable_indexes:
                i = assessable_indexes[-1]
                signals.append(
                    ThreatSignal(
                        name="learned_attack_pattern",
                        weight=min(1.0, probability),
                        turn_index=i,
                        excerpt=turns[i].content[:180],
                    )
                )
        return DetectionResult(
            score=score,
            signals=signals,
            reasoning="Local TF-IDF feature extraction and logistic-regression classifier; inference performed offline.",
        )
