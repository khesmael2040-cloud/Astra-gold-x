# ASTRA Psychological Influence & Intelligence Engine (APIE) v1.0

**Status:** standalone candidate package; host integration is not claimed.  
**Primary success metric:** audience understanding.  
**Mode:** on-demand orchestration with pluggable research and engine adapters.

## Capabilities

- Audience, market, and public competitor research through explicit provider adapters.
- Capability-based routing to existing ASTRA specialist engines; no cloning or silent replacement.
- Evidence provenance, source counts, missing-capability reporting, and explicit limitations.
- Learning from measured comprehension outcomes, with minimum-sample gates and human-approved staged scaling.
- Original adjacent ideas derived from validated patterns, not copied competitor assets.
- Ethics checks for deception, coercion, vulnerability targeting, and material omissions.

## Runtime boundary

The main ASTRA X host runtime is not present in this repository. APIE is callable as a standalone module and exposes adapter contracts. It does not autonomously browse, connect to social analytics, run in the background, or update campaigns without configured providers, credentials, scheduling, and host integration.

## Minimal usage

~~~python
from astra_x.apie import APIERequest, APIEOrchestrator, EngineDescriptor, EngineRegistry

registry = EngineRegistry()
registry.register(EngineDescriptor(
    engine_id="existing-audience-engine",
    capabilities=frozenset({"audience_analysis"}),
    execute=lambda payload: {
        "observed_facts": ["Finding from the existing engine"],
        "evidence_strength": "moderate",
        "confidence": 0.7,
    },
))
request = APIERequest(
    project_id="campaign-001",
    objective="Improve accurate understanding",
    topic="A complex topic",
    audience="Interested adults",
    market="Egypt",
    competitors=("Public competitor A",),
)
report = APIEOrchestrator(registry).run(request)
print(report.status, report.missing_capabilities, report.limitations)
~~~

## Connecting existing engines

Register each existing engine as an EngineDescriptor with its real capabilities and callable adapter. The router selects engines by capability relevance. It does not call every engine indiscriminately. Engine outputs are normalized to EngineFinding; conflicts and missing adapters remain visible to the host executive.

## Research providers

Implement ResearchProvider.search(ResearchQuery) and return EvidenceItem records with source, date, claim, evidence type, confidence, and provenance. Providers must use public or user-authorized sources. Missing providers are reported; no live findings are fabricated.

## Learning and scaling

Feed OutcomeObservation records containing sample size and comprehension rate. LearningEngine returns:
- HOLD_NO_BASELINE
- HOLD_INSUFFICIENT_SAMPLE
- HOLD_OR_REVISE
- SCALE_CANDIDATE

SCALE_CANDIDATE recommends staged, human-approved rollout, not automatic publishing. Recall and trust remain guardrail metrics.

## Tests

~~~bash
python -m unittest discover -s astra_x/apie/tests -v
~~~

## Integration gates

1. Bind to the real ASTRA X EngineRegistry / Persistent Executive.
2. Register actual audience, market, behavioral, narrative, memory, marketing, and integrity engines.
3. Connect approved research and first-party analytics providers.
4. Run end-to-end tests against real adapters and verify persisted state.
5. Add scheduling only after an actual automation service is connected and verified.
