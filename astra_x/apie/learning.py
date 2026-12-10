"""Conservative performance learning and staged scaling recommendations."""
from __future__ import annotations
import math
from collections import defaultdict
from typing import Dict, Iterable, List, Tuple
from .models import LearningDecision, OutcomeObservation

def _wilson_interval(rate: float, n: int, z: float = 1.96) -> Tuple[float, float]:
    denominator = 1.0 + z * z / n
    center = (rate + z * z / (2.0 * n)) / denominator
    margin = z * math.sqrt((rate * (1.0 - rate) / n) + z * z / (4.0 * n * n)) / denominator
    return max(0.0, center - margin), min(1.0, center + margin)

class LearningEngine:
    def __init__(self, min_sample_size: int = 30, min_lift: float = 0.03):
        if min_sample_size < 1 or min_lift < 0:
            raise ValueError("Invalid learning policy.")
        self.min_sample_size, self.min_lift = min_sample_size, min_lift

    @staticmethod
    def _aggregate(rows: List[OutcomeObservation]):
        total = sum(x.sample_size for x in rows)
        return total, sum(x.comprehension_rate * x.sample_size for x in rows) / total

    def evaluate(self, observations: Iterable[OutcomeObservation]):
        groups: Dict[Tuple[str, str], List[OutcomeObservation]] = defaultdict(list)
        for row in observations:
            groups[(row.campaign_id, row.variant_id)].append(row)
        decisions = []
        for (campaign, variant), rows in sorted(groups.items()):
            n, mean = self._aggregate(rows)
            baseline_rows = [row for (cid, _), group in groups.items()
                             if cid == campaign for row in group if row.is_baseline]
            if any(x.is_baseline for x in rows):
                baseline_rows = rows
            if not baseline_rows:
                decisions.append(LearningDecision(
                    campaign, variant, "HOLD_NO_BASELINE", n, mean, None, None,
                    _wilson_interval(mean, n), "A comparable baseline is required.",
                    "Collect a baseline before promoting this variant."))
                continue
            bn, baseline = self._aggregate(baseline_rows)
            lift, interval = mean - baseline, _wilson_interval(mean, n)
            if n < self.min_sample_size or bn < self.min_sample_size:
                status = "HOLD_INSUFFICIENT_SAMPLE"
                rationale = f"Need at least {self.min_sample_size} observations in both groups."
                next_step = "Continue measurement; do not scale yet."
            elif lift >= self.min_lift and interval[0] > baseline:
                status = "SCALE_CANDIDATE"
                rationale = "Observed comprehension lift clears threshold and approximate lower bound exceeds baseline mean."
                next_step = "Recommend staged, human-approved rollout; monitor recall and trust."
            else:
                status = "HOLD_OR_REVISE"
                rationale = "Evidence does not yet support a reliable comprehension improvement."
                next_step = "Inspect clarity, audience fit, confounders, and alternative explanations."
            decisions.append(LearningDecision(
                campaign, variant, status, n, mean, baseline, lift, interval,
                rationale, next_step, True))
        return tuple(decisions)
