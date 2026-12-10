"""Generate original adjacent ideas from validated patterns, not copied assets."""
from __future__ import annotations
import re
from typing import Iterable
from .models import IdeaCandidate, IdeaSeed

_TRANSFORMS = (
    ("problem_reframe", "Reframe the same audience need as a practical problem.", "Explainer / diagnostic checklist"),
    ("case_lens", "Translate the insight into a realistic case or scenario.", "Case-led story"),
    ("myth_test", "Turn the insight into a testable misconception or question.", "Myth-versus-evidence"),
    ("decision_guide", "Convert the insight into a decision framework.", "Decision guide"),
    ("analogy_lens", "Explain the insight through a fresh analogy.", "Visual metaphor"),
    ("comparison_lens", "Compare legitimate approaches and their trade-offs.", "Evidence-led comparison"),
)

def _tokens(value: str):
    return set(re.findall(r"[a-z0-9\\u0600-\\u06ff]+", value.casefold()))

class IdeaGenerator:
    def generate(self, seeds: Iterable[IdeaSeed], limit_per_seed: int = 4):
        if limit_per_seed < 1:
            return ()
        results, seen = [], set()
        for seed in sorted(seeds, key=lambda x: (-x.validated_strength, x.seed_id)):
            if seed.validated_strength < 0.60:
                continue
            for transform_id, angle, fmt in _TRANSFORMS[:limit_per_seed]:
                title = f"{seed.title}: {transform_id.replace('_', ' ').title()}"
                key = frozenset(_tokens(title))
                if not key or key in seen:
                    continue
                seen.add(key)
                results.append(IdeaCandidate(
                    f"{seed.seed_id}__{transform_id}", title,
                    f"{angle} Core insight: {seed.core_insight}", fmt,
                    seed.audience_need, seed.seed_id,
                    (transform_id, "pattern-derived-original"), seed.provenance))
        return tuple(results)
