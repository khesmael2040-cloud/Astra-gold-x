"""Canonical, dependency-free data contracts for APIE."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping, Optional, Tuple

@dataclass(frozen=True)
class EvidenceItem:
    evidence_id: str
    source_id: str
    source_name: str
    claim: str
    evidence_type: str
    observed_at: str
    url: Optional[str] = None
    confidence: float = 0.5
    tags: Tuple[str, ...] = ()
    provenance: Mapping[str, Any] = field(default_factory=dict)
    def __post_init__(self):
        if not self.evidence_id or not self.source_id or not self.claim.strip():
            raise ValueError("Evidence requires id, source id, and claim.")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Evidence confidence must be between 0 and 1.")

@dataclass(frozen=True)
class APIERequest:
    project_id: str
    objective: str
    topic: str
    audience: str
    market: str
    competitors: Tuple[str, ...] = ()
    channels: Tuple[str, ...] = ()
    required_capabilities: Tuple[str, ...] = ()
    constraints: Tuple[str, ...] = ()
    research_limit: int = 40
    def __post_init__(self):
        for name in ("project_id", "objective", "topic", "audience", "market"):
            if not getattr(self, name).strip():
                raise ValueError(f"{name} must not be empty.")
        if not 1 <= self.research_limit <= 200:
            raise ValueError("research_limit must be between 1 and 200.")

@dataclass(frozen=True)
class EngineFinding:
    engine_id: str
    capabilities: Tuple[str, ...]
    observed_facts: Tuple[str, ...] = ()
    hypotheses: Tuple[str, ...] = ()
    evidence_strength: str = "unknown"
    alternatives: Tuple[str, ...] = ()
    risks: Tuple[str, ...] = ()
    recommendation: str = ""
    confidence: float = 0.0
    provenance: Tuple[str, ...] = ()
    status: str = "complete"
    def __post_init__(self):
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("Engine confidence must be between 0 and 1.")

@dataclass(frozen=True)
class OutcomeObservation:
    campaign_id: str
    variant_id: str
    sample_size: int
    comprehension_rate: float
    recall_rate: Optional[float] = None
    trust_rate: Optional[float] = None
    collected_at: str = ""
    source: str = ""
    is_baseline: bool = False
    def __post_init__(self):
        if self.sample_size < 1:
            raise ValueError("sample_size must be positive.")
        if not 0.0 <= self.comprehension_rate <= 1.0:
            raise ValueError("comprehension_rate must be between 0 and 1.")
        for name in ("recall_rate", "trust_rate"):
            value = getattr(self, name)
            if value is not None and not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1.")

@dataclass(frozen=True)
class LearningDecision:
    campaign_id: str
    variant_id: str
    status: str
    sample_size: int
    observed_comprehension: Optional[float]
    baseline_comprehension: Optional[float]
    estimated_lift: Optional[float]
    confidence_interval: Optional[Tuple[float, float]]
    rationale: str
    next_step: str
    human_approval_required: bool = True

@dataclass(frozen=True)
class IdeaSeed:
    seed_id: str
    title: str
    core_insight: str
    audience_need: str
    validated_strength: float
    tags: Tuple[str, ...] = ()
    provenance: Tuple[str, ...] = ()
    def __post_init__(self):
        if not 0.0 <= self.validated_strength <= 1.0:
            raise ValueError("validated_strength must be between 0 and 1.")

@dataclass(frozen=True)
class IdeaCandidate:
    idea_id: str
    title: str
    angle: str
    format_hint: str
    audience_need: str
    derived_from: str
    novelty_tags: Tuple[str, ...] = ()
    provenance: Tuple[str, ...] = ()

@dataclass(frozen=True)
class APIEReport:
    project_id: str
    research_evidence: Tuple[EvidenceItem, ...]
    engine_findings: Tuple[EngineFinding, ...]
    missing_capabilities: Tuple[str, ...]
    idea_candidates: Tuple[IdeaCandidate, ...]
    coverage: Mapping[str, int]
    status: str
    limitations: Tuple[str, ...] = ()
