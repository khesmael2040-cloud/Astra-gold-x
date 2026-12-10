"""On-demand APIE orchestrator; host wiring and autonomous scheduling are external."""
from .ideas import IdeaGenerator
from .models import APIEReport, APIERequest
from .registry import EngineRegistry
from .research import MarketIntelligenceService, ResearchProvider

DEFAULT_CAPABILITIES = (
    "audience_analysis", "cognitive_analysis", "emotional_context",
    "market_analysis", "competitor_analysis", "behavioral_science",
    "narrative_design", "attention_design", "memory_learning",
    "campaign_strategy", "ethical_review",
)

class APIEOrchestrator:
    """Coordinates existing specialist engines through capability adapters."""
    def __init__(self, registry: EngineRegistry, research_providers=(), idea_generator=None):
        self.registry = registry
        self.research = MarketIntelligenceService(research_providers)
        self.idea_generator = idea_generator or IdeaGenerator()

    def run(self, request: APIERequest, idea_seeds=()):
        required = request.required_capabilities or DEFAULT_CAPABILITIES
        if not request.competitors:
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
        for descriptor in selected:
            provided.update(descriptor.capabilities.intersection(required))
            try:
                findings.append(self.registry.run(descriptor, payload))
            except Exception as exc:
                limitations.append(f"Engine {descriptor.engine_id} failed: {type(exc).__name__}: {exc}")
        missing = tuple(sorted(set(required) - provided))
        if missing:
            limitations.append("No registered adapter provides: " + ", ".join(missing))
        if not selected:
            limitations.append("No specialist engine adapters are registered.")
        ideas = self.idea_generator.generate(idea_seeds)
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
