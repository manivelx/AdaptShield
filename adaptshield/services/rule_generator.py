from __future__ import annotations

from adaptshield.core.models import RuleDraft, ThreatSignal


class RuleGenerator:
    def generate(self, signals: list[ThreatSignal]) -> RuleDraft:
        signal_names = sorted({signal.name for signal in signals})
        conditions = " AND ".join(
            f'conversation_contains(signal="{name}")' for name in signal_names
        )
        if not conditions:
            conditions = 'conversation_contains(signal="unknown")'

        dsl = (
            f"DRAFT ONLY (NOT EXECUTABLE): IF {conditions} "
            "THEN recommend_block AND require_human_review"
        )
        explanation = (
            "Non-executable recommendation derived from matched signals. It does not "
            "block traffic, log events, or retrain a model. A human must review and "
            "validate this draft before any separate enforcement system could use it."
        )
        rule_suffix = "_".join(signal_names) or "unknown"
        return RuleDraft(name=f"block_{rule_suffix}", dsl=dsl, explanation=explanation)
