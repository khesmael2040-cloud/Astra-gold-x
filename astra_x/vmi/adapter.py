"""VMI runtime adapter: deterministic candidate selection and CMO emission.

This module is intentionally isolated. ASTRA X's existing engines pass their
already-computed intent/locks/provider capabilities into VMI. It does not rewrite
scripts, generate media, or modify the protected 14-layer master prompt.
"""
from __future__ import annotations
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

SCHEMA = "ASTRA_VMI_CMO_1.0"
WEIGHTS = {
    "intent_fit": 25, "emotional_fit": 20, "clarity": 20,
    "medical_safety": 15, "continuity": 10, "feasibility": 10,
}
VALID_MECHANISMS = {
    "REVEAL", "ASSEMBLY", "MORPH", "ORBIT", "GUIDED_TRAVEL",
    "LAYERED_EMERGENCE", "MACRO_TO_MICRO", "PULSE_FLOW", "FLOAT_DRIFT",
    "TRACE_CALLOUT", "TRANSFORMATION", "STILLNESS",
}
VALID_INTENSITIES = {"MINIMAL", "LOW", "MEDIUM", "HIGH"}


@dataclass
class Candidate:
    candidate_id: str
    mechanism: str
    camera: str = "STATIC"
    style: str = "CLEAN_BASE"
    sound: str = "DIALOGUE_ONLY"
    intensity: str = "LOW"
    scores: Dict[str, int] = field(default_factory=dict)
    conflicts: List[str] = field(default_factory=list)
    requires_features: List[str] = field(default_factory=list)

    def validate(self) -> None:
        if not self.candidate_id.strip():
            raise ValueError("candidate_id must not be empty")
        if self.mechanism not in VALID_MECHANISMS:
            raise ValueError(f"Unknown mechanism: {self.mechanism}")
        if self.intensity not in VALID_INTENSITIES:
            raise ValueError(f"Unknown intensity: {self.intensity}")
        unknown = set(self.scores) - set(WEIGHTS)
        if unknown:
            raise ValueError(f"Unknown score criteria: {sorted(unknown)}")
        for key, value in self.scores.items():
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= 100:
                raise ValueError(f"Invalid score for {key}: {value!r}")


@dataclass
class VMIRequest:
    shot_id: str
    duration_sec: float
    intent: Dict[str, Any]
    candidates: List[Candidate]
    locks: Dict[str, Any] = field(default_factory=dict)
    provider_features: List[str] = field(default_factory=list)
    sequence_profile: Dict[str, Any] = field(default_factory=dict)


@dataclass
class VMIResult:
    status: str
    selected_candidate: Optional[Dict[str, Any]]
    cmo: Optional[Dict[str, Any]]
    evaluations: List[Dict[str, Any]]
    reason: Optional[str] = None


def score_candidate(candidate: Candidate) -> float:
    candidate.validate()
    # Missing dimensions are conservatively scored as zero.
    return round(sum(weight * candidate.scores.get(key, 0) / 100
                    for key, weight in WEIGHTS.items()), 2)


def evaluate_candidate(candidate: Candidate, locks: Dict[str, Any],
                      provider_features: Optional[List[str]] = None) -> Dict[str, Any]:
    candidate.validate()
    provider_features = provider_features or []
    hard_failures = list(candidate.conflicts)
    adaptations: List[str] = []
    if locks.get("medical_accuracy_required") and candidate.scores.get("medical_safety", 0) < 80:
        hard_failures.append("MEDICAL_SAFETY_GATE")
    if locks.get("identity_locked") and locks.get("candidate_changes_identity"):
        hard_failures.append("IDENTITY_LOCK_CONFLICT")
    if locks.get("dialogue_locked") and candidate.sound != "DIALOGUE_ONLY":
        adaptations.append("DUCK_OR_REMOVE_NON_DIALOGUE_SOUND")
    missing = sorted(set(candidate.requires_features) - set(provider_features))
    if missing:
        adaptations.append("FEATURE_UNAVAILABLE:" + ",".join(missing))
    if locks.get("dense_text") and candidate.camera in {"ORBIT", "FAST_MOVE", "COMPLEX"}:
        adaptations.append("SIMPLIFY_CAMERA_FOR_TEXT")
    if locks.get("medical_explanation") and candidate.intensity == "HIGH":
        adaptations.append("REDUCE_MOTION_INTENSITY")
    status = "BLOCK" if hard_failures else ("ADAPT" if adaptations else "SAFE")
    return {
        "candidate_id": candidate.candidate_id,
        "status": status,
        "hard_failures": hard_failures,
        "adaptations": adaptations,
        "missing_features": missing,
        "score": score_candidate(candidate),
    }


class VMIAdapter:
    """Public runtime facade. Call evaluate(request) from the ASTRA X shot pipeline."""

    def evaluate(self, request: VMIRequest) -> VMIResult:
        if not request.shot_id.strip():
            raise ValueError("shot_id must not be empty")
        if request.duration_sec <= 0:
            raise ValueError("duration_sec must be positive")
        if not request.intent:
            raise ValueError("intent is required; VMI will not invent upstream intent")
        if not request.candidates:
            return VMIResult("BLOCKED", None, None, [], "NO_CANDIDATES")

        evaluations = [
            evaluate_candidate(c, request.locks, request.provider_features)
            for c in request.candidates
        ]
        viable = [e for e in evaluations if e["status"] != "BLOCK"]
        if not viable:
            return VMIResult("BLOCKED", None, None, evaluations, "ALL_CANDIDATES_BLOCKED")
        selected_eval = sorted(viable, key=lambda e: (-e["score"], e["candidate_id"]))[0]
        selected = next(c for c in request.candidates
                       if c.candidate_id == selected_eval["candidate_id"])
        cmo = self._emit_cmo(request, selected, selected_eval)
        return VMIResult(selected_eval["status"], asdict(selected), cmo, evaluations,
                         "HIGHEST_SCORING_VIABLE_CANDIDATE")

    @staticmethod
    def _emit_cmo(request: VMIRequest, selected: Candidate,
                   evaluation: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "schema_version": SCHEMA,
            "shot_id": request.shot_id,
            "duration_sec": request.duration_sec,
            "status": "ADAPTED" if evaluation["status"] == "ADAPT" else "SELECTED",
            "intent": request.intent,
            "animation_dna": {
                "mechanism": selected.mechanism,
                "intensity": selected.intensity,
                "camera": selected.camera,
            },
            "art_style_dna": {"style": selected.style},
            "sound_dna": {"sound": selected.sound, "dialogue_priority": "ABSOLUTE"},
            "compatibility": {
                "status": evaluation["status"],
                "conflicts": evaluation["hard_failures"],
                "adaptations": evaluation["adaptations"],
                "missing_features": evaluation["missing_features"],
            },
            "selection": {
                "candidate_id": selected.candidate_id,
                "score": evaluation["score"],
                "reason": "HIGHEST_SCORING_VIABLE_CANDIDATE",
            },
            "qa": {
                "prompt_audit": "NOT_RUN",
                "render_audit": "NOT_RUN",
                "sequence_similarity": "NOT_RUN",
                "acceptance": "PENDING",
            },
            "fallback": {
                "mechanism": "STILLNESS",
                "style": "CLEAN_BASE",
                "sound": "DIALOGUE_ONLY",
            },
        }
