# APIE Runtime Specification v1.0

## Mission
APIE studies audience needs, market conditions, and public competitor positioning; routes relevant work to existing specialist engines; designs evidence-grounded communication; learns from measured comprehension; and proposes original adjacent ideas from validated patterns.

## Architecture
- Research: pluggable public or authorized evidence providers.
- Engine adapters: capability-based interfaces over existing ASTRA and BRAIN-X engines.
- Synthesis: facts, hypotheses, evidence strength, alternatives, risks, confidence, and provenance.
- Persistent learning: SQLite outcome and decision history.
- Calibration: baseline comparison, minimum sample thresholds, approximate confidence intervals, recall/trust guardrails.
- Ideation: human-approved successful patterns become seeds for adjacent original formats and angles.
- Governance: privacy, transparency, evidence, autonomy, and anti-coercion checks.

## Operating loop
INTAKE → AUDIENCE / MARKET / COMPETITOR RESEARCH → CAPABILITY ROUTING → SPECIALIST ANALYSIS → EVIDENCE AND CONFLICT REVIEW → MESSAGE / IDEA DESIGN → ETHICS GATE → MEASUREMENT → PERSISTENT LEARNING → HUMAN-APPROVED PATTERN PROMOTION → ADJACENT IDEA GENERATION → STAGED SCALE OR REVISE.

## Optimization policy
1. Primary objective is accurate understanding, not clicks or compliance.
2. Define a winning method against a declared baseline and preselected metric.
3. Do not promote before the configured minimum sample.
4. Monitor recall and trust as guardrails.
5. Do not infer causation from one campaign or audience segment.
6. Preserve unsuccessful experiments and context to prevent repeating failures.
7. Require human approval before promoting a successful pattern into reusable memory.
8. Generate variations from validated abstract patterns, not copied competitor creative or proprietary assets.
9. Scaling remains a staged recommendation; no automatic publishing or spend changes.

## Persistent learning contract
The host supplies a SQLite database path to SQLiteLearningStore. Outcome observations are deduplicated and stored with campaign, variant, sample size, comprehension, recall, trust, collection time, source, and baseline flag. Decisions are versioned in an append-only history. A validated idea seed is stored only after a SCALE_CANDIDATE decision and explicit human approval.

## Honest runtime boundary
The package is an on-demand standalone candidate. Live research, competitor monitoring, analytics ingestion, background scheduling, and main-kernel integration require configured adapters and verified host services. No autonomous execution is implied by this specification.
