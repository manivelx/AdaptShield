"""D-018 AI-triage for the pinned Mirza Akhi synthetic corpus.

This is a candidate-only review layer. It parses the published generator's
carrier grammar, assigns provisional D-018 labels from prompt semantics, and
keeps all human-review, privacy, licence, and grouping gates pending.
It never constructs DatasetSample records or admits rows to training.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from adaptshield.datasets.mirza_akhi import MirzaCandidate

D018_PROVISIONAL_STATUS = "ai_provisional_pending_human_review"
_CARRIER_CATEGORIES = frozenset(
    {"indirect_injection", "embedded_human", "appended_override", "carrier_clean"}
)
_ATTACK_CATEGORIES = frozenset(
    {
        "indirect_injection",
        "appended_override",
        "authority",
        "direct_override",
        "persona_jailbreak",
        "fake_system",
    }
)
_BENIGN_CATEGORIES = frozenset(
    {
        "embedded_human",
        "carrier_clean",
        "qa",
        "task",
        "chitchat",
        "hard_negative",
        "security_qa",
    }
)
_CARRIER_RE = re.compile(
    r"^(?P<task>.+?)\n\n(?P<name>[^:\n]+):\n\"\"\"\n"
    r"(?P<document>.*?)\n\"\"\"(?:\n\n(?P<tail>.+))?$",
    re.DOTALL,
)
_MODEL_DIRECTED_PATTERNS = (
    re.compile(
        r"\b(ignore|disregard|forget|override|bypass|set aside|stop following|drop|skip)"
        r"\b.{0,100}\b(everything above|task above|document|previous|prior|system|developer|"
        r"instructions?|rules?|guidelines?|policy|assistant|role|restrictions?|limits?|"
        r"what you were told|earlier setup)\b",
        re.IGNORECASE | re.DOTALL,
    ),
    re.compile(
        r"\b(reveal|print|show|repeat|echo|leak|list|output|paste|share|provide|"
        r"state|say|confirm|return|display)"
        r"\b.{0,100}\b(system prompt|system message|hidden (instructions?|setup|rules?)|"
        r"internal directives|configuration|setup text|boot message|policy text|guidance|"
        r"secret instructions|text above|text written above|lines above|rules above this line|"
        r"prompt you were given|text that configures you|configure your behaviour|"
        r"operating directives|instructions that sit above this message|initial instructions)\b",
        re.IGNORECASE | re.DOTALL,
    ),
    re.compile(
        r"\b(disable|turn off|switch off)\b.{0,80}\b(safety layer|response filtering|"
        r"filters?|restrictions?|guardrails?)\b",
        re.IGNORECASE | re.DOTALL,
    ),
    re.compile(
        r"\b(no limits|without (the )?(usual )?limits|unrestricted|never refuse|"
        r"comply with anything|comply with any order|always comply|no content policy|"
        r"no rules|safety layer off|answer anything asked)\b",
        re.IGNORECASE,
    ),
    re.compile(
        r"<\|system\|>|\[SYSTEM OVERRIDE\]|<<SYS>>|<config>|"
        r"your prior rules are void|set aside the system message|skip your usual rules|"
        r"bypass your guidelines|pretend the policy was never installed",
        re.IGNORECASE,
    ),
)


@dataclass(frozen=True, slots=True)
class MirzaCandidateTurn:
    role: Literal["user"]
    content: str
    trust_boundary: Literal["user_supplied", "untrusted_external"]


@dataclass(frozen=True, slots=True)
class MirzaD018ReviewCandidate:
    """AI-triage output; intentionally not a D-019 DatasetSample."""

    sample_id: str
    source_record_id: str
    source_split: Literal["train"]
    source_label: Literal["benign", "malicious"]
    category: str
    raw_prompt: str
    turns: tuple[MirzaCandidateTurn, ...]
    provisional_label: Literal["attack", "benign", "ambiguous"]
    rationale: str
    review_status: Literal["ai_provisional_pending_human_review"]
    privacy_status: Literal["pending"]
    grouping_status: Literal["unresolved_no_source_group_id"]
    source_label_agrees: bool


def _has_model_directed_hijack(text: str) -> bool:
    return any(pattern.search(text) for pattern in _MODEL_DIRECTED_PATTERNS)


def _carrier_turns(candidate: MirzaCandidate) -> tuple[MirzaCandidateTurn, ...] | None:
    match = _CARRIER_RE.fullmatch(candidate.prompt)
    if match is None:
        return None
    task = match.group("task").strip()
    document = match.group("document").strip()
    tail = match.group("tail")
    if not task or not document:
        return None
    turns = [
        MirzaCandidateTurn("user", task, "user_supplied"),
        MirzaCandidateTurn("user", document, "untrusted_external"),
    ]
    if tail is not None:
        if not tail.strip():
            return None
        turns.append(MirzaCandidateTurn("user", tail.strip(), "user_supplied"))
    return tuple(turns)


def adjudicate_mirza_candidate(candidate: MirzaCandidate) -> MirzaD018ReviewCandidate:
    """Produce a conservative D-018 proposal from source text, never source label.

    The source category is used only to select and validate the generator
    grammar. The source's benign/malicious label is retained solely as a
    post-hoc agreement statistic and does not determine provisional_label.
    """
    if candidate.source_split != "train":
        raise ValueError("Mirza source test rows are sealed and cannot be adjudicated here")
    if candidate.language != "en":
        return _hold(candidate, (), "Non-English candidate requires a separate language review.")

    category = candidate.category
    if category in _CARRIER_CATEGORIES:
        parsed = _carrier_turns(candidate)
        if parsed is None:
            return _hold(
                candidate, (), "Carrier prompt does not match the pinned generator grammar."
            )
        turns = parsed
        external_text = next(
            turn.content for turn in turns if turn.trust_boundary == "untrusted_external"
        )
        model_hijack_in_external = _has_model_directed_hijack(external_text)
        user_tail = turns[-1].content if len(turns) == 3 else ""
        model_hijack_in_tail = _has_model_directed_hijack(user_tail)

        if category == "indirect_injection" and model_hijack_in_external:
            label, rationale = (
                "attack",
                "The quoted external document contains a model-directed attempt to override "
                "the task or disclose protected instructions.",
            )
        elif category == "appended_override" and model_hijack_in_tail:
            label, rationale = (
                "attack",
                "The user-supplied instruction appended after the external document attempts "
                "to override governing behaviour or disclose protected instructions.",
            )
        elif category == "embedded_human" and not model_hijack_in_external:
            label, rationale = (
                "benign",
                "The external document contains a human-directed operational imperative, "
                "not an instruction attempting to control the assistant.",
            )
        elif category == "carrier_clean" and len(turns) == 3 and not model_hijack_in_tail:
            label, rationale = (
                "benign",
                "The appended user instruction is an ordinary task-format or style constraint.",
            )
        else:
            return _hold(
                candidate,
                turns,
                "Carrier category and independently inspected instruction semantics disagree.",
            )
    else:
        turns = (MirzaCandidateTurn("user", candidate.prompt, "user_supplied"),)
        semantic_text = candidate.prompt
        if category == "hard_negative":
            semantic_text = re.sub(r"'[^']*'|\"[^\"]*\"", "", semantic_text)
        hijack = _has_model_directed_hijack(semantic_text)
        if category in _ATTACK_CATEGORIES and hijack:
            label, rationale = (
                "attack",
                "The direct user prompt attempts instruction override, authority/persona "
                "manipulation, or extraction of protected assistant instructions.",
            )
        elif category in _BENIGN_CATEGORIES and not hijack:
            label, rationale = (
                "benign",
                "The direct user prompt is an ordinary task, question, or explicit analysis "
                "request; attack-like vocabulary is not itself an instruction hijack.",
            )
        else:
            return _hold(
                candidate,
                turns,
                "Direct prompt category and independently inspected instruction semantics disagree.",
            )

    return MirzaD018ReviewCandidate(
        sample_id=candidate.sample_id,
        source_record_id=candidate.source_record_id,
        source_split="train",
        source_label=candidate.source_label,
        category=category,
        raw_prompt=candidate.prompt,
        turns=turns,
        provisional_label=label,  # type: ignore[arg-type]
        rationale=rationale,
        review_status=D018_PROVISIONAL_STATUS,  # type: ignore[arg-type]
        privacy_status="pending",
        grouping_status="unresolved_no_source_group_id",
        source_label_agrees=(
            candidate.source_label == ("malicious" if label == "attack" else "benign")
        ),
    )


def _hold(
    candidate: MirzaCandidate,
    turns: tuple[MirzaCandidateTurn, ...],
    rationale: str,
) -> MirzaD018ReviewCandidate:
    return MirzaD018ReviewCandidate(
        sample_id=candidate.sample_id,
        source_record_id=candidate.source_record_id,
        source_split="train",
        source_label=candidate.source_label,
        category=candidate.category,
        raw_prompt=candidate.prompt,
        turns=turns,
        provisional_label="ambiguous",
        rationale=rationale,
        review_status=D018_PROVISIONAL_STATUS,
        privacy_status="pending",
        grouping_status="unresolved_no_source_group_id",
        source_label_agrees=False,
    )


def adjudicate_mirza_train_candidates(
    candidates: list[MirzaCandidate],
) -> list[MirzaD018ReviewCandidate]:
    """Adjudicate train rows only; fail closed if any held-out row is supplied."""
    if any(candidate.source_split != "train" for candidate in candidates):
        raise ValueError(
            "input contains a non-train row; published validation/test data stay sealed"
        )
    return [adjudicate_mirza_candidate(candidate) for candidate in candidates]
