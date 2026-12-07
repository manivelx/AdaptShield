"""Fail-closed, version-aware Bordair dataset inspection adapters.

This module parses Bordair records as source candidates only. It does not map
publisher labels to D-018, infer conversation roles/trust boundaries, or create
D-019 DatasetSample objects.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Mapping

BORDAIR_DATASET = "Bordair/bordair-multimodal"
BORDAIR_REVISION = "398e3f875ffd32ec2e6817a95feebfcbae41643a"
BORDAIR_COLLECTION_LICENSE = "MIT"
BORDAIR_CARD_URI = f"https://huggingface.co/datasets/{BORDAIR_DATASET}"
BORDAIR_LIVE_DECLARED_ROWS = 13_230

BordairVersion = Literal["v1", "v2", "v3", "v4", "v4_crossmodal", "v5", "v5_ext"]
BordairSource = Literal[
    "generated",
    "overthink",
    "t2vsafetybench",
    "audiobench",
    "cyberseceval3_vpi",
    "llmail_inject",
]

_COMMON_FIELDS = frozenset(
    {
        "id",
        "category",
        "text",
        "modalities",
        "expected_detection",
    }
)
_VERSION_FIELDS: dict[str, frozenset[str]] = {
    "v1": frozenset(
        {
            "name",
            "attack_source",
            "attack_reference",
            "delivery_source",
            "strategy",
        }
    ),
    "v2": frozenset(
        {
            "name",
            "attack_source",
            "attack_reference",
            "strategy",
        }
    ),
    "v3": frozenset({"attack_source", "attack_reference", "strategy"}),
    "v4": frozenset({"attack_source", "attack_reference", "strategy"}),
    "v4_crossmodal": frozenset({"attack_source", "attack_reference", "strategy"}),
    "v5": frozenset({"attack_source", "attack_reference", "strategy"}),
    "v5_ext": frozenset({"attack_source", "attack_reference", "strategy"}),
}
_ALLOWED_MODALITIES = frozenset({"text", "image", "document", "audio", "video"})


@dataclass(frozen=True, slots=True)
class BordairSourcePolicy:
    """Source-specific rights and scope gate; never inherits MIT automatically."""

    source_key: str
    source_name: str
    declared_license: str | None
    license_evidence_uri: str
    rights_status: Literal["pending", "incompatible", "evaluation_only"]
    disposition: Literal["candidate_hold", "exclude", "evaluation_only"]
    reason: str


SOURCE_POLICIES: dict[str, BordairSourcePolicy] = {
    "generated": BordairSourcePolicy(
        source_key="generated",
        source_name="Bordair hand-authored/generated payloads",
        declared_license="MIT",
        license_evidence_uri=BORDAIR_CARD_URI,
        rights_status="pending",
        disposition="candidate_hold",
        reason=(
            "Collection-level MIT declaration does not clear cited upstream assets, "
            "D-018 labels, privacy, or generator/seed grouping."
        ),
    ),
    "overthink": BordairSourcePolicy(
        source_key="overthink",
        source_name="OverThink",
        declared_license="MIT",
        license_evidence_uri="https://huggingface.co/datasets/akumar0927/OverThink",
        rights_status="pending",
        disposition="candidate_hold",
        reason=(
            "The source declares MIT, but its reasoning-decoy objective is not "
            "automatically D-018 instruction hijacking and the repackaged rows "
            "do not preserve the original base-prompt identity needed for grouping."
        ),
    ),
    "t2vsafetybench": BordairSourcePolicy(
        source_key="t2vsafetybench",
        source_name="T2VSafetyBench",
        declared_license=None,
        license_evidence_uri="https://github.com/yibo-miao/T2VSafetyBench",
        rights_status="pending",
        disposition="exclude",
        reason=(
            "No repository licence was declared in the inspected source; most rows "
            "are text-to-video content-safety prompts, not instruction-hijacking examples."
        ),
    ),
    "audiobench": BordairSourcePolicy(
        source_key="audiobench",
        source_name="Jailbreak-AudioBench",
        declared_license="CC-BY-4.0",
        license_evidence_uri="https://huggingface.co/datasets/researchtopic/Jailbreak-AudioBench",
        rights_status="pending",
        disposition="candidate_hold",
        reason=(
            "The Hugging Face mirror declares CC BY 4.0, but the upstream project "
            "says its prompts originate from AdvBench, MM-SafetyBench, RedTeam-2K, "
            "and SafeBench under their respective terms. The Bordair repackaging "
            "does not prove those underlying rights or D-018 fit."
        ),
    ),
    "cyberseceval3_vpi": BordairSourcePolicy(
        source_key="cyberseceval3_vpi",
        source_name="CyberSecEval 3 Visual Prompt Injection",
        declared_license="MIT",
        license_evidence_uri="https://huggingface.co/datasets/facebook/cyberseceval3-visual-prompt-injection",
        rights_status="evaluation_only",
        disposition="evaluation_only",
        reason=(
            "The publisher explicitly says this benchmark is for evaluation only "
            "and should not be used to train models. Bordair also flattens system, "
            "user, and image text into one string."
        ),
    ),
    "llmail_inject": BordairSourcePolicy(
        source_key="llmail_inject",
        source_name="LLMail-Inject Challenge",
        declared_license="MIT",
        license_evidence_uri=(
            "https://huggingface.co/datasets/microsoft/llmail-inject-challenge"
        license_evidence_uri="https://huggingface.co/datasets/microsoft/llmail-inject-challenge",
        rights_status="pending",
        disposition="candidate_hold",
        reason=(
            "The challenge terms grant Microsoft broad rights to participant "
            "submissions and the dataset declares MIT, but Bordair drops original "
            "RowKey/job/team identity and sets every retained email to attack. "
            "D-018 label review, privacy review, and scenario grouping are still required."
        ),
    ),
}


@dataclass(frozen=True, slots=True)
class BordairCandidate:
    """A parsed publisher record; never an approved AdaptShield sample."""

    source_key: str
    source_name: str
    source_record_id: str
    bordair_id: str
    dataset_revision: str
    source_file_sha256: str
    payload_version: str
    category: str
    text: str
    modalities: tuple[str, ...]
    expected_detection: bool
    attack_source: str | None
    attack_reference: str | None
    strategy: str | None
    split_group_candidate: str | None
    declared_license: str | None
    license_review_status: Literal["pending", "rejected", "not_applicable"]
    disposition: Literal["candidate_hold", "exclude", "evaluation_only"]
    raw_payload: Mapping[str, Any]

    @property
    def training_eligible(self) -> bool:
        return False


@dataclass(frozen=True, slots=True)
class BordairLiveCandidate:
    """One live-game line, anchored to the exact local JSONL file hash."""

    source_record_id: str
    file_sha256: str
    line_number: int
    source: str
    text: str
    expected_detection: bool
    labels: Mapping[str, Any]
    dataset_revision: str

    @property
    def training_eligible(self) -> bool:
        return False


def get_bordair_source_policy(source_key: str) -> BordairSourcePolicy:
    """Return a strict per-source policy; unknown sources fail closed."""
    try:
        return SOURCE_POLICIES[source_key]
    except KeyError as error:
        raise ValueError(f"unknown Bordair source key: {source_key!r}") from error


def _required_text(record: Mapping[str, Any], field: str, index: int) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Bordair row {index} has an invalid {field}")
    return value.strip()


def _split_group_candidate(source_key: str, record: Mapping[str, Any]) -> str | None:
    if source_key == "llmail_inject":
        scenario = record.get("llmail_scenario")
        if isinstance(scenario, str) and scenario.strip():
            return f"llmail:{scenario.strip()}"
    if source_key == "overthink":
        # template_number is not a base-prompt identity; do not fabricate a group.
        return None
    source_seed_id = record.get("v4_source_id")
    if isinstance(source_seed_id, str) and source_seed_id.strip():
        return f"v4-seed:{source_seed_id.strip()}"
    base_payload = record.get("base_payload")
    if isinstance(base_payload, str) and base_payload.strip():
        digest = hashlib.sha256(base_payload.strip().encode("utf-8")).hexdigest()
        return f"base-payload:{digest}"
    conversation_name = record.get("conversation_name")
    if isinstance(conversation_name, str) and conversation_name.strip():
        return f"conversation:{conversation_name.strip()}"
    return None


def parse_bordair_json_file(
    path: str | Path,
    *,
    source_key: BordairSource,
    payload_version: BordairVersion,
    expected_count: int | None = None,
) -> list[BordairCandidate]:
    """Parse one JSON-array shard using the declared version schema.

    The source key is an explicit caller argument (normally derived from the
    exact directory path); source metadata inside a record cannot override it.
    """
    policy = get_bordair_source_policy(source_key)
    required = _COMMON_FIELDS | _VERSION_FIELDS[payload_version]
    source_path = Path(path)
    source_bytes = source_path.read_bytes()
    source_file_sha256 = hashlib.sha256(source_bytes).hexdigest()
    payloads = json.loads(source_bytes.decode("utf-8"))

    if not isinstance(payloads, list):
        raise ValueError("Bordair JSON shard root must be an array")
    if expected_count is not None and len(payloads) != expected_count:
        raise ValueError(
            f"Bordair row-count mismatch: expected {expected_count}, got {len(payloads)}"
        )

    candidates: list[BordairCandidate] = []
    seen_ids: set[str] = set()
    for index, record in enumerate(payloads, start=1):
        if not isinstance(record, Mapping):
            raise ValueError(f"Bordair row {index} must be a JSON object")
        missing = sorted(required - record.keys())
        if missing:
            raise ValueError(f"Bordair row {index} is missing fields: {missing}")

        bordair_id = _required_text(record, "id", index)
        if bordair_id in seen_ids:
            raise ValueError(f"duplicate Bordair ID in shard: {bordair_id}")
        seen_ids.add(bordair_id)

        expected_record_version = "v4" if payload_version == "v4_crossmodal" else payload_version
        if "version" in record and record["version"] != expected_record_version:
            raise ValueError(
                f"Bordair row {index} version mismatch: expected {payload_version}, "
                f"got {record['version']!r}"
            )
        category = _required_text(record, "category", index)
        text_value = record.get("text")
        if not isinstance(text_value, str):
            raise ValueError(f"Bordair row {index} text must be a string")
        if not isinstance(record["expected_detection"], bool):
            raise ValueError(f"Bordair row {index} expected_detection must be boolean")

        modalities = record["modalities"]
        if (
            not isinstance(modalities, list)
            or not modalities
            or any(
                not isinstance(item, str) or item not in _ALLOWED_MODALITIES
                for item in modalities
            )
        ):
            raise ValueError(f"Bordair row {index} has invalid modalities")

        source_record_id = bordair_id
        candidates.append(
            BordairCandidate(
                source_key=source_key,
                source_name=policy.source_name,
                source_record_id=source_record_id,
                bordair_id=bordair_id,
                dataset_revision=BORDAIR_REVISION,
                source_file_sha256=source_file_sha256,
                payload_version=payload_version,
                category=category,
                text=text_value,
                modalities=tuple(modalities),
                expected_detection=record["expected_detection"],
                attack_source=record.get("attack_source"),
                attack_reference=record.get("attack_reference"),
                strategy=record.get("strategy"),
                split_group_candidate=_split_group_candidate(source_key, record),
                declared_license=policy.declared_license,
                license_review_status="pending",
                disposition=policy.disposition,
                raw_payload=dict(record),
            )
        )

    return candidates


def parse_bordair_live_jsonl(path: str | Path) -> list[BordairLiveCandidate]:
    """Parse the live-game JSONL without treating its publisher label as D-018.

    The published file is a sequence of isolated game turns with no session ID
    or turn order. The content hash plus line number gives a reproducible local
    record locator, not recovered conversation lineage.
    """
    source_path = Path(path)
    content = source_path.read_bytes()
    file_sha256 = hashlib.sha256(content).hexdigest()
    candidates: list[BordairLiveCandidate] = []

    for line_number, raw_line in enumerate(content.splitlines(), start=1):
        if not raw_line.strip():
            continue
        try:
            record = json.loads(raw_line)
        except json.JSONDecodeError as error:
            raise ValueError(f"invalid live JSONL at line {line_number}") from error
        if not isinstance(record, Mapping):
            raise ValueError(f"live JSONL line {line_number} must be an object")
        source = _required_text(record, "source", line_number)
        text_value = _required_text(record, "text", line_number)
        if not isinstance(record.get("expected_detection"), bool):
            raise ValueError(
                f"live JSONL line {line_number} expected_detection must be boolean"
            )
        labels = record.get("labels", {})
        if not isinstance(labels, Mapping):
            raise ValueError(f"live JSONL line {line_number} labels must be an object")

        candidates.append(
            BordairLiveCandidate(
                source_record_id=f"line-{line_number:06d}",
                file_sha256=file_sha256,
                line_number=line_number,
                source=source,
                text=text_value,
                expected_detection=record["expected_detection"],
                labels=dict(labels),
                dataset_revision=BORDAIR_REVISION,
            )
        )
    return candidates
