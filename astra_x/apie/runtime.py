"""On-demand APIE orchestrator; host wiring and autonomous scheduling are external."""
from concurrent.futures import ThreadPoolExecutor
from .ideas import IdeaGenerator
from .models import APIEReport, APIERequest, OutcomeObservation
from .registry import EngineRegistry
from .research import MarketIntelligenceService

DEFAULT_CAPABILITIES = (
    "audience_analysis", "cognitive_analysis", "emotional_context",
    "market_analysis", "competitor_analysis", "behavioral_science",
    "narrative_design", "attention_design", "memory_learning",
    "campaign_strategy", "ethical_review",
)

class APIEOrchestrator:
    """Coordinates relevant existing specialist engines through capability adapters."""
    def __init__(self, registry: EngineRegistry, research_providers=(), idea_generator=None,
                 max_workers=8, learning_service=None):
        self.registry = registry
        self.research = MarketIntelligenceService(research_providers)
        self.idea_generator = idea_generator or IdeaGenerator()
        self.max_workers = max(1, max_workers)
        self.learning_service = learning_service

    def record_outcome(self, observation: OutcomeObservation):
        if self.learning_service is None:
            raise RuntimeError("Configure a persistent AdaptiveLearningService before recording outcomes.")
        return self.learning_service.record_and_evaluate(observation)

    def generate_learned_ideas(self):
        if self.learning_service is None:
            return ()
        return self.learning_service.generate_from_approved_patterns(self.idea_generator)

    def run(self, request: APIERequest, idea_seeds=()):
        required = request.required_capabilities or DEFAULT_CAPABILITIES
        if not request.competitors and not request.required_capabilities:
            required = tuple(x for x in required if x != "competitor_analysis")
        research = self.research.collect(request)
        selected = self.registry.select(required)
        provided, findings, limitations = set(), [], list(research.limitations)
        payload = {
            "request": request,
            "research_evidence": research.evidence,
            "audience_signals": research.audience_signals,
            "market_signals": research.market_signals,
            "competitor_signals": research.competitor_signals,
            "constraints": request.constraints,
        }
        def invoke(descriptor):
            try:
                return self.registry.run(descriptor, payload), None
            except Exception as exc:
                return None, f"Engine {descriptor.engine_id} failed: {type(exc).__name__}: {exc}"
        if selected:
            with ThreadPoolExecutor(max_workers=min(self.max_workers, len(selected))) as pool:
                for finding, error in pool.map(invoke, selected):
                    if finding is not None:
                        findings.append(finding)
                    if error:
                        limitations.append(error)
            for descriptor in selected:
                provided.update(descriptor.capabilities.intersection(required))
        missing = tuple(sorted(set(required) - provided))
        if missing:
            limitations.append("No registered adapter provides: " + ", ".join(missing))
        if not selected:
            limitations.append("No specialist engine adapters are registered.")
        seeds = list(idea_seeds)
        if self.learning_service is not None:
            seeds.extend(self.learning_service.store.approved_idea_seeds())
        ideas = self.idea_generator.generate(seeds)
        coverage = {
            "evidence_items": len(research.evidence), "sources": research.source_count,
            "audience_signals": len(research.audience_signals),
            "market_signals": len(research.market_signals),
            "competitor_signals": len(research.competitor_signals),
            "engines_selected": len(selected), "engine_findings": len(findings),
            "ideas_generated": len(ideas),
        }
        status = "READY_FOR_REVIEW" if findings or research.evidence else "BLOCKED_NO_INPUTS"
        if limitations and status != "BLOCKED_NO_INPUTS":
            status = "PARTIAL_REVIEW"
        return APIEReport(request.project_id, research.evidence, tuple(findings),
                          missing, ideas, coverage, status, tuple(limitations))
