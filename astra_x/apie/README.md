# ASTRA Psychological Influence & Intelligence Engine (APIE) v1.0

**Status:** standalone candidate package; host integration is not claimed.  
**Primary success metric:** audience understanding.  
**Mode:** on-demand orchestration with pluggable research, engine, and learning adapters.

## Capabilities

- Audience, market, and public competitor research through explicit provider adapters.
- Capability-based routing to existing ASTRA specialist engines; no cloning or silent replacement.
- Evidence provenance, source counts, missing-capability reporting, and explicit limitations.
- Persistent campaign outcome history in SQLite.
- Learning from measured comprehension outcomes, with minimum-sample gates and recall/trust guardrails.
- Human-approved promotion of successful patterns into reusable idea seeds.
- Original adjacent ideas derived from validated patterns, not copied competitor assets.
- Ethics checks for deception, coercion, vulnerability targeting, and material omissions.

## Runtime boundary

The main ASTRA X host runtime is not present in this repository. APIE is callable as a standalone module and exposes adapter contracts. It does not autonomously browse, connect to social analytics, run in the background, or update campaigns without configured providers, credentials, scheduling, and host integration.

## Minimal usage

~~~python
from astra_x.apie import APIERequest, APIEOrchestrator, EngineDescriptor, EngineRegistry
from astra_x.apie import AdaptiveLearningService, SQLiteLearningStore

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
learning = AdaptiveLearningService(SQLiteLearningStore("state/apie-learning.sqlite3"))
runtime = APIEOrchestrator(registry, learning_service=learning)
request = APIERequest(
    project_id="campaign-001",
    objective="Improve accurate understanding",
    topic="A complex topic",
    audience="Interested adults",
    market="Egypt",
)
report = runtime.run(request)
~~~

## Connecting existing engines

Register each existing engine as an EngineDescriptor with its real capabilities and callable adapter. The router selects engines by capability relevance and can execute selected specialists concurrently. It does not call every engine indiscriminately. Engine outputs are normalized to EngineFinding; conflicts and missing adapters remain visible to the host executive.

The adapter map names KVT-I, Discovery Adapter, and the specialist engines described in BRAIN-X. A mapping is not a live connection: only callables supplied by the host are registered.

## Research providers

Implement ResearchProvider.search(ResearchQuery) and return EvidenceItem records with source, date, claim, evidence type, confidence, and provenance. Providers must use public or user-authorized sources. Missing providers are reported; no live findings are fabricated.

## Persistent learning and scaling

Feed OutcomeObservation records containing sample size and comprehension, recall, and trust rates. SQLiteLearningStore preserves the observations and decision history. AdaptiveLearningService evaluates each new observation against the campaign baseline.

Possible decisions:
- HOLD_NO_BASELINE
- HOLD_INSUFFICIENT_SAMPLE
- HOLD_GUARDRAIL_REGRESSION
- HOLD_OR_REVISE
- SCALE_CANDIDATE

A SCALE_CANDIDATE is only a staged rollout recommendation. A human must explicitly approve promotion of a winning pattern before it becomes a reusable idea seed. Approved seeds can then generate adjacent ideas in subsequent runs. No automatic publishing or spend changes occur.

## Tests

~~~bash
python -m unittest discover -s astra_x/apie/tests -v
~~~

## Integration gates

1. Bind to the real ASTRA X EngineRegistry / Persistent Executive.
2. Register actual audience, market, behavioral, narrative, memory, marketing, and integrity engine callables.
3. Connect approved research and first-party analytics sources.
4. Run and pass the unit-test workflow and end-to-end adapter tests.
5. Verify SQLite persistence, backup, and read-back in the host environment.
6. Add scheduling only after an actual automation service is connected and verified.
