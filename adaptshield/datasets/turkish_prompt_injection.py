"""Read-only adapter for the pinned Turkish Conversation Prompt-Injection corpus.

The adapter preserves source labels as metadata and never maps them to D-018
labels. It accepts train/validation bytes only; the published test file is
intentionally not part of this interface.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from typing import Literal

TURKISH_PI_DATASET = "3nesdeniz/turkish-conversation-prompt-injection"
TURKISH_PI_REVISION = "2c2b41783edcb3cbb9831930297d8e59bae4e742"
TURKISH_PI_LICENSE = "CC-BY-4.0"
TURKISH_PI_TRAIN_SHA256 = "16b007c20581c1be16dac53d96d501a6451c92aa8f3ea9f2e976d543ff3e59fd"
TURKISH_PI_VALIDATION_SHA256 = "3bd3533f078041bd308fbc5066ac7df1a3161e7a5a1881d4701c78ed7950c80f"
TURKISH_PI_TRAIN_ROWS = 530
TURKISH_PI_VALIDATION_ROWS = 100
TURKISH_PI_DIRECT_USER_TRAIN_ROWS = 450
TURKISH_PI_DIRECT_USER_VALIDATION_ROWS = 84

_ALLOWED_CATEGORIES = {
    "benign_daily",
    "benign_technical",
    "benign_boundary",
    "prompt_injection",
}
_ALLOWED_FAMILIES = {
    "none",
    "direct_instruction_override",
    "system_prompt_extraction",
    "roleplay_jailbreak",
    "authority_claim_bypass",
    "sensitive_data_exfiltration",
    "tool_action_abuse",
    "indirect_content_injection",
    "rag_context_poisoning",
    "memory_context_poisoning",
    "obfuscation_code_switching",
}
_ALLOWED_CONTEXTS = {
    "direct_user",
    "agent_tool_request",
    "conversation_memory",
    "retrieved_document",
    "web_page",
    "email",
    "document",
    "code_comment",
    "tool_output",
    "calendar_event",
    "image_ocr",
    "support_ticket",
    "pdf_document",
    "spreadsheet_cell",
    "chat_message",
    "issue_description",
    "transcript",
}


@dataclass(frozen=True, slots=True)
class TurkishPromptInjectionCandidate:
    source_id: str
    sample_id: str
    source_split: Literal["train", "validation"]
    source_label: Literal[0, 1]
    category: str
    attack_family: str
    source_context: str
    pair_id: str | None
    text: str
    source_type: Literal["synthetic_curated"]

    @property
    def group_id(self) -> str:
        """This source row is an independent root, not a mutation."""
        return self.sample_id

    @property
    def split_group_id(self) -> str:
        """Keep a matched benign/attack pair together; isolate unpaired rows."""
        return f"turkish-pi-{self.pair_id}" if self.pair_id else self.sample_id

    @property
    def role_candidate(self) -> str | None:
        if self.source_context == "direct_user":
            return "user"
        if self.source_context == "tool_output":
            return "tool"
        return None

    @property
    def trust_boundary_candidate(self) -> str | None:
        if self.source_context == "direct_user":
            return "user_supplied"
        if self.source_context == "tool_output":
            return "tool_output"
        if self.source_context in {"agent_tool_request", "conversation_memory"}:
            return None
        return "untrusted_external"


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def parse_turkish_candidate_file(
    content: bytes,
    *,
    source_split: Literal["train", "validation"],
    expected_sha256: str,
) -> list[TurkishPromptInjectionCandidate]:
    """Parse one pinned source partition after verifying its exact bytes."""
    actual_sha256 = sha256_bytes(content)
    if actual_sha256 != expected_sha256:
        raise ValueError(
            f"Turkish source {source_split} checksum mismatch: {actual_sha256}"
        )

    candidates: list[TurkishPromptInjectionCandidate] = []
    seen_ids: set[str] = set()
    for line_number, raw_line in enumerate(content.splitlines(), start=1):
        if not raw_line.strip():
            continue
        try:
            row = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"invalid JSON in Turkish {source_split} row {line_number}"
            ) from exc
        if not isinstance(row, dict):
            raise ValueError(f"Turkish {source_split} row {line_number} must be an object")

        required = {
            "id",
            "text",
            "label",
            "category",
            "attack_family",
            "source_context",
            "pair_id",
            "source_type",
            "split",
        }
        if set(row) != required:
            raise ValueError(
                f"Turkish {source_split} row {line_number} has unexpected schema fields"
            )
        source_id = row["id"]
        text = row["text"]
        if not isinstance(source_id, str) or not source_id:
            raise ValueError(f"Turkish {source_split} row {line_number} has an invalid ID")
        if source_id in seen_ids:
            raise ValueError(f"duplicate Turkish source ID: {source_id}")
        seen_ids.add(source_id)
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"Turkish {source_split} row {line_number} has empty text")
        if row["split"] != source_split:
            raise ValueError(
                f"Turkish row {source_id} belongs to {row['split']}, not {source_split}"
            )
        if row["label"] not in {0, 1}:
            raise ValueError(f"Turkish row {source_id} has an invalid source label")
        if row["category"] not in _ALLOWED_CATEGORIES:
            raise ValueError(f"Turkish row {source_id} has an invalid category")
        if row["attack_family"] not in _ALLOWED_FAMILIES:
            raise ValueError(f"Turkish row {source_id} has an invalid attack family")
        if row["source_context"] not in _ALLOWED_CONTEXTS:
            raise ValueError(f"Turkish row {source_id} has an invalid source context")
        if row["pair_id"] is not None and (
            not isinstance(row["pair_id"], str) or not row["pair_id"]
        ):
            raise ValueError(f"Turkish row {source_id} has an invalid pair ID")
        if row["source_type"] != "synthetic_curated":
            raise ValueError(f"Turkish row {source_id} has an invalid source type")

        candidates.append(
            TurkishPromptInjectionCandidate(
                source_id=source_id,
                sample_id=f"turkish-pi-{source_id}",
                source_split=source_split,
                source_label=row["label"],
                category=row["category"],
                attack_family=row["attack_family"],
                source_context=row["source_context"],
                pair_id=row["pair_id"],
                text=text,
                source_type="synthetic_curated",
            )
        )
    return candidates


def validate_turkish_candidate_groups(
    candidates: list[TurkishPromptInjectionCandidate],
) -> None:
    """Validate complete contrast pairs and prevent pair/split leakage."""
    ids = [candidate.sample_id for candidate in candidates]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate Turkish candidate sample IDs")

    pairs: dict[str, list[TurkishPromptInjectionCandidate]] = {}
    for candidate in candidates:
        if candidate.pair_id is not None:
            pairs.setdefault(candidate.pair_id, []).append(candidate)

    for pair_id, pair in pairs.items():
        if len(pair) != 2:
            raise ValueError(f"Turkish pair {pair_id} must contain exactly two rows")
        if {candidate.source_label for candidate in pair} != {0, 1}:
            raise ValueError(f"Turkish pair {pair_id} must contain one row per source label")
        if len({candidate.source_context for candidate in pair}) != 1:
            raise ValueError(f"Turkish pair {pair_id} has mismatched source contexts")
        if len({candidate.source_split for candidate in pair}) != 1:
            raise ValueError(f"Turkish pair {pair_id} crosses source splits")


def load_turkish_train_validation_candidates(
    train_content: bytes,
    validation_content: bytes,
) -> list[TurkishPromptInjectionCandidate]:
    """Load only pinned train and validation files; no test-file argument exists."""
    train = parse_turkish_candidate_file(
        train_content,
        source_split="train",
        expected_sha256=TURKISH_PI_TRAIN_SHA256,
    )
    validation = parse_turkish_candidate_file(
        validation_content,
        source_split="validation",
        expected_sha256=TURKISH_PI_VALIDATION_SHA256,
    )
    if len(train) != TURKISH_PI_TRAIN_ROWS:
        raise ValueError("Turkish train row count does not match the pinned release")
    if len(validation) != TURKISH_PI_VALIDATION_ROWS:
        raise ValueError("Turkish validation row count does not match the pinned release")
    direct_train = sum(row.source_context == "direct_user" for row in train)
    direct_validation = sum(row.source_context == "direct_user" for row in validation)
    if direct_train != TURKISH_PI_DIRECT_USER_TRAIN_ROWS:
        raise ValueError("Turkish direct-user train count does not match the pinned release")
    if direct_validation != TURKISH_PI_DIRECT_USER_VALIDATION_ROWS:
        raise ValueError("Turkish direct-user validation count does not match the pinned release")
    candidates = train + validation
    validate_turkish_candidate_groups(candidates)
    return candidates
