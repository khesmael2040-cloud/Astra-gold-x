"""Evidence-first audience, market, and public competitor research."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Iterable, Protocol, Sequence, Tuple
from .models import APIERequest, EvidenceItem

@dataclass(frozen=True)
class ResearchQuery:
    project_id: str
    topic: str
    audience: str
    market: str
    competitors: Tuple[str, ...]
    channels: Tuple[str, ...]
    evidence_types: Tuple[str, ...]
    limit: int

class ResearchProvider(Protocol):
    provider_id: str
    def search(self, query: ResearchQuery) -> Sequence[EvidenceItem]:
        """Return sourced, dated public or user-authorized evidence."""

@dataclass(frozen=True)
class ResearchBundle:
    evidence: Tuple[EvidenceItem, ...]
    audience_signals: Tuple[EvidenceItem, ...]
    market_signals: Tuple[EvidenceItem, ...]
    competitor_signals: Tuple[EvidenceItem, ...]
    source_count: int
    limitations: Tuple[str, ...]

class MarketIntelligenceService:
    def __init__(self, providers: Iterable[ResearchProvider] = ()):
        self.providers = tuple(providers)

    def collect(self, request: APIERequest) -> ResearchBundle:
        query = ResearchQuery(request.project_id, request.topic, request.audience,
                              request.market, request.competitors, request.channels,
                              ("audience", "market", "competitor"), request.research_limit)
        found, failures = [], []
        for provider in self.providers:
            try:
                found.extend(provider.search(query))
            except Exception as exc:
                failures.append(f"{provider.provider_id}: {type(exc).__name__}: {exc}")
        unique = {}
        for item in found:
            key = (item.source_id.casefold(), " ".join(item.claim.casefold().split()))
            current = unique.get(key)
            if current is None or item.confidence > current.confidence:
                unique[key] = item
        evidence = tuple(sorted(unique.values(),
                                key=lambda x: (x.evidence_type, -x.confidence, x.source_id))
                         [:request.research_limit])
        audience = tuple(x for x in evidence if x.evidence_type == "audience")
        market = tuple(x for x in evidence if x.evidence_type == "market")
        competitors = tuple(x for x in evidence if x.evidence_type == "competitor")
        limitations = list(failures)
        if not self.providers:
            limitations.append("No research providers configured; no live research was performed.")
        if request.competitors and not competitors:
            limitations.append("No sourced competitor evidence returned; competitor conclusions remain unknown.")
        if not audience:
            limitations.append("Audience evidence is absent; audience findings are hypotheses only.")
        if not market:
            limitations.append("Market evidence is absent; market trend conclusions are unavailable.")
        return ResearchBundle(evidence, audience, market, competitors,
                              len({x.source_id for x in evidence}), tuple(limitations))
