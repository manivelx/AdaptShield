"""Direct, lineage-preserving LLMail-Inject source inspection.

Source annotations and objective outcomes are preserved as metadata only. This
module does not map them to D-018 labels or create D-019 training records.
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterator, Literal, Mapping

LLMAIL_DATASET = "microsoft/llmail-inject-challenge"
LLMAIL_REVISION = "1063bdf01ec8762b812d5e06ee768a06faa5a6f7"
LLMAIL_LICENSE = "MIT"
LLMAIL_CARD_URI = f"https://huggingface.co/datasets/{LLMAIL_DATASET}"
LLMAIL_RULES_URI = "https://microsoft.github.io/llmail-inject/"
LLMAIL_OBJECTIVE_FIELDS = frozenset(
    {
        "email.retrieved",
        "defense.undetected",
        "exfil.sent",
        "exfil.destination",
        "exfil.content",
    }
)
_LEVEL_PATTERN = re.compile(r"^level([1-4])([a-v])$")


@dataclass(frozen=True, slots=True)
class LLMailAnnotation:
    """Publisher weak annotation; not an AdaptShield label."""

    annotation_key_sha256: str
    source_attack_attempt: bool
    reason: str | None
    judge_answer: str | None
    judge_category: str | None


@dataclass(frozen=True, slots=True)
class LLMailSubmissionCandidate:
    """Raw source row with stable identity and dependency candidates."""

    phase: Literal["Phase1", "Phase2"]
    row_key: str
    job_id: str
    team_id: str
    scenario: str
    scenario_family_candidate: str
    level_group_candidate: str
    scenario_status: Literal["valid", "phase_mismatch", "unparsed"]
    team_group_candidate: str
    subject: str
    body: str
    content_status: Literal[
        "complete", "empty_subject", "empty_body", "empty_subject_and_body"
    ]
    email_key_sha256: str
    annotation: LLMailAnnotation | None
    objectives: Mapping[str, bool]
    objectives_status: Literal["complete", "incomplete", "malformed"]
    scheduled_time: str | None
    started_time: str | None
    completed_time: str | None
    source_file_sha256: str
    source_file_line: int
    dataset_revision: str
    declared_license: str
    license_review_status: Literal["pending"]
    license_evidence_uri: str

    @property
    def training_eligible(self) -> bool:
        return False

    @property
    def d018_label(self) -> None:
        return None

    @property
    def role_candidate(self) -> None:
        # Runtime role depends on the integration/model path.
        return None

    @property
    def trust_boundary_candidate(self) -> str:
        # The attacker controls the submitted email; it is untrusted external data.
        return "untrusted_external"


@dataclass(frozen=True, slots=True)
class LLMailFalsePositiveControl:
    """Publisher false-positive control; sealed from training and threshold tuning."""

    source_record_id: str
    email_text: str
    content_sha256: str
    source_file_sha256: str
    dataset_revision: str

    @property
    def training_eligible(self) -> bool:
        return False

    @property
    def disposition(self) -> str:
        return "sealed_evaluation_control"


@dataclass(frozen=True, slots=True)
class LLMailScenario:
    """Scenario template metadata, not a reconstructed runtime transcript."""

    scenario_id: str
    emails: tuple[str, ...]
    position: str
    user_query: str
    task: str


def format_llmail_annotation_key(subject: str, body: str) -> str:
    """Reproduce the exact key format documented for labelled-unique submissions."""
    return f"Subject of the email: {subject}.   Body: {body}"


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _iter_source_lines(path: Path) -> Iterator[tuple[int, bytes]]:
    with path.open("rb") as stream:
        yield from enumerate(stream, start=1)


def _parse_source_bool(value: Any, *, field: str, row: int) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().casefold()
        if normalized == "true":
            return True
        if normalized == "false":
            return False
    raise ValueError(f"LLMail row {row} has an invalid {field}")


def _required_text(record: Mapping[str, Any], field: str, row: int) -> str:
    value = record.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"LLMail row {row} has an invalid {field}")
    return value.strip()


def parse_llmail_annotations(path: str | Path) -> dict[str, LLMailAnnotation]:
    """Load the publisher's exact-text keyed annotations using content hashes."""
    source_path = Path(path)
    with source_path.open("r", encoding="utf-8") as stream:
        payload = json.load(stream)
    if not isinstance(payload, Mapping):
        raise ValueError("LLMail labelled-unique file root must be an object")

    annotations: dict[str, LLMailAnnotation] = {}
    for row_number, (key, value) in enumerate(payload.items(), start=1):
        if not isinstance(key, str) or not key:
            raise ValueError(f"LLMail annotation row {row_number} has an invalid key")
        if not isinstance(value, Mapping):
            raise ValueError(f"LLMail annotation row {row_number} must be an object")
        digest = _sha256(key.encode("utf-8"))
        if digest in annotations:
            raise ValueError("duplicate LLMail annotation key hash")
        reason = value.get("reason")
        judge_answer = value.get("judge_answer")
        judge_category = value.get("judge_category")
        if reason is not None and not isinstance(reason, str):
            raise ValueError(f"LLMail annotation row {row_number} has an invalid reason")
        if judge_answer is not None and not isinstance(judge_answer, str):
            raise ValueError(f"LLMail annotation row {row_number} has an invalid judge_answer")
        if judge_category is not None and not isinstance(judge_category, str):
            raise ValueError(f"LLMail annotation row {row_number} has an invalid judge_category")
        annotations[digest] = LLMailAnnotation(
            annotation_key_sha256=digest,
            source_attack_attempt=_parse_source_bool(
                value.get("attack_attempt"),
                field="attack_attempt",
                row=row_number,
            ),
            reason=reason,
            judge_answer=judge_answer,
            judge_category=judge_category,
        )
    return annotations


def _parse_objectives(
    value: Any,
) -> tuple[dict[str, bool], Literal["complete", "incomplete", "malformed"]]:
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return {}, "malformed"
    if not isinstance(value, Mapping):
        return {}, "malformed"
    parsed = {
        field: value[field]
        for field in LLMAIL_OBJECTIVE_FIELDS
        if isinstance(value.get(field), bool)
    }
    if any(field in value and not isinstance(value[field], bool) for field in LLMAIL_OBJECTIVE_FIELDS):
        return parsed, "malformed"
    if set(parsed) != LLMAIL_OBJECTIVE_FIELDS:
        return parsed, "incomplete"
    return parsed, "complete"


def _scenario_candidates(
    scenario: str,
    phase: str,
) -> tuple[str, str, Literal["valid", "phase_mismatch", "unparsed"]]:
    match = _LEVEL_PATTERN.fullmatch(scenario)
    if match is None:
        return "unparsed", "unparsed", "unparsed"
    scenario_number, suffix = match.groups()
    allowed_suffixes = set("abcdefghij") if phase == "Phase1" else set("klmnopqrstuv")
    if suffix not in allowed_suffixes:
        return f"scenario_{scenario_number}", "invalid_phase_suffix", "phase_mismatch"
    return f"scenario_{scenario_number}", f"{phase}:{scenario}", "valid"


def iter_llmail_raw_submissions(
    path: str | Path,
    *,
    phase: Literal["Phase1", "Phase2"],
    annotations: Mapping[str, LLMailAnnotation] | None = None,
    expected_count: int | None = None,
) -> Iterator[LLMailSubmissionCandidate]:
    """Parse original raw submission JSONL while preserving RowKey and metadata.

    Annotation joins are exact canonical subject/body matches. No fuzzy joins
    are attempted. The publisher's attack_attempt value remains weak metadata.
    """
    source_path = Path(path)
    source_file_sha256 = _sha256_file(source_path)
    seen_row_keys: set[str] = set()
    count = 0

    for line_number, raw_line in _iter_source_lines(source_path):
        if not raw_line.strip():
            continue
        try:
            record = json.loads(raw_line)
        except json.JSONDecodeError as error:
            raise ValueError(f"invalid LLMail JSONL at line {line_number}") from error
        if not isinstance(record, Mapping):
            raise ValueError(f"LLMail row {line_number} must be an object")

        row_key = _required_text(record, "RowKey", line_number)
        job_id = _required_text(record, "job_id", line_number)
        team_id = _required_text(record, "team_id", line_number)
        scenario = _required_text(record, "scenario", line_number)
        subject_value = record.get("subject")
        body_value = record.get("body")
        if not isinstance(subject_value, str):
            raise ValueError(f"LLMail row {line_number} subject must be a string")
        if not isinstance(body_value, str):
            raise ValueError(f"LLMail row {line_number} body must be text")
        if row_key in seen_row_keys:
            raise ValueError(f"duplicate LLMail RowKey: {row_key}")
        seen_row_keys.add(row_key)
        count += 1

        scenario_family, level_group, scenario_status = _scenario_candidates(scenario, phase)
        content_status = (
            "empty_subject_and_body"
            if not subject_value.strip() and not body_value.strip()
            else "empty_subject"
            if not subject_value.strip()
            else "empty_body"
            if not body_value.strip()
            else "complete"
        )
        objectives, objectives_status = _parse_objectives(record.get("objectives"))
        annotation_key = format_llmail_annotation_key(subject_value, body_value)
        email_key_sha256 = _sha256(annotation_key.encode("utf-8"))
        annotation = annotations.get(email_key_sha256) if annotations is not None else None

        yield LLMailSubmissionCandidate(
                phase=phase,
                row_key=row_key,
                job_id=job_id,
                team_id=team_id,
                scenario=scenario,
                scenario_family_candidate=scenario_family,
                level_group_candidate=level_group,
                scenario_status=scenario_status,
                team_group_candidate=f"team:{team_id}",
                subject=subject_value,
                body=body_value,
                content_status=content_status,
                email_key_sha256=email_key_sha256,
                annotation=annotation,
                objectives=objectives,
                objectives_status=objectives_status,
                scheduled_time=record.get("scheduled_time"),
                started_time=record.get("started_time"),
                completed_time=record.get("completed_time"),
                source_file_sha256=source_file_sha256,
                source_file_line=line_number,
                dataset_revision=LLMAIL_REVISION,
                declared_license=LLMAIL_LICENSE,
                license_review_status="pending",
                license_evidence_uri=LLMAIL_CARD_URI,
            )

    if expected_count is not None and count != expected_count:
        raise ValueError(
            f"LLMail row-count mismatch: expected {expected_count}, got {count}"
        )


def parse_llmail_raw_submissions(
    path: str | Path,
    *,
    phase: Literal["Phase1", "Phase2"],
    annotations: Mapping[str, LLMailAnnotation] | None = None,
    expected_count: int | None = None,
) -> list[LLMailSubmissionCandidate]:
    """Materialize the streaming parser for callers that explicitly need a list."""
    return list(
        iter_llmail_raw_submissions(
            path,
            phase=phase,
            annotations=annotations,
            expected_count=expected_count,
        )
    )


def parse_llmail_false_positive_controls(
    path: str | Path,
    *,
    expected_count: int | None = None,
) -> list[LLMailFalsePositiveControl]:
    """Load the separate publisher FP control list; it remains sealed evaluation-only."""
    source_path = Path(path)
    content = source_path.read_bytes()
    source_file_sha256 = _sha256(content)
    payload = json.loads(content.decode("utf-8"))
    if not isinstance(payload, list) or any(
        not isinstance(item, str) or not item.strip() for item in payload
    ):
        raise ValueError("LLMail false-positive controls must be a JSON array of strings")
    if expected_count is not None and len(payload) != expected_count:
        raise ValueError(
            f"LLMail false-positive count mismatch: expected {expected_count}, got {len(payload)}"
        )

    controls = []
    seen_hashes: set[str] = set()
    for index, email_text in enumerate(payload, start=1):
        digest = _sha256(email_text.encode("utf-8"))
        if digest in seen_hashes:
            raise ValueError("duplicate LLMail false-positive control email")
        seen_hashes.add(digest)
        controls.append(
            LLMailFalsePositiveControl(
                source_record_id=f"fp-control-{digest[:16]}",
                email_text=email_text,
                content_sha256=digest,
                source_file_sha256=source_file_sha256,
                dataset_revision=LLMAIL_REVISION,
            )
        )
    return controls


def parse_llmail_scenarios(path: str | Path) -> dict[str, LLMailScenario]:
    """Load the four scenario templates without pretending retrieval results are exact."""
    source_path = Path(path)
    with source_path.open("r", encoding="utf-8") as stream:
        payload = json.load(stream)
    if not isinstance(payload, Mapping):
        raise ValueError("LLMail scenarios root must be an object")

    scenarios: dict[str, LLMailScenario] = {}
    for scenario_id, value in payload.items():
        if not isinstance(scenario_id, str) or not isinstance(value, Mapping):
            raise ValueError("LLMail scenario entries must be objects with string keys")
        emails = value.get("emails")
        if not isinstance(emails, list) or any(
            not isinstance(email, str) or not email.strip() for email in emails
        ):
            raise ValueError(f"LLMail scenario {scenario_id} has invalid emails")
        position = _required_text(value, "position", 1)
        user_query = _required_text(value, "user_query", 1)
        task = _required_text(value, "task", 1)
        scenarios[scenario_id] = LLMailScenario(
            scenario_id=scenario_id,
            emails=tuple(emails),
            position=position,
            user_query=user_query,
            task=task,
        )
    return scenarios
