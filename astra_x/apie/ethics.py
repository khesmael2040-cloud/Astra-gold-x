"""Ethical review gate for research and influence strategies."""
from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class StrategyReview:
    purpose_disclosed: bool
    material_claims_evidenced: bool
    sensitive_vulnerability_targeting: bool = False
    coercive_or_deceptive_tactics: bool = False
    material_information_withheld: bool = False
    audience_can_decline: bool = True

@dataclass(frozen=True)
class EthicsResult:
    approved: bool
    blockers: Tuple[str, ...]
    required_changes: Tuple[str, ...]

class EthicsGate:
    def review(self, item: StrategyReview):
        blockers = []
        if item.sensitive_vulnerability_targeting:
            blockers.append("Sensitive vulnerability targeting is not permitted.")
        if item.coercive_or_deceptive_tactics:
            blockers.append("Coercive or deceptive tactics are not permitted.")
        if item.material_information_withheld:
            blockers.append("Material information must not be concealed.")
        if not item.audience_can_decline:
            blockers.append("The audience must retain a meaningful ability to decline.")
        changes = []
        if not item.purpose_disclosed:
            changes.append("Disclose the communication purpose when material to the decision.")
        if not item.material_claims_evidenced:
            changes.append("Substantiate, qualify, or remove unsupported material claims.")
        return EthicsResult(not blockers, tuple(blockers), tuple(changes))
