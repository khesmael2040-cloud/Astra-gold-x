# ASTRA X — VMI Runtime Adapter v1.0

**Status:** standalone runtime package committed to the repository; not yet connected to the main ASTRA X application/runtime.

## Boundary
VMI is a decision engine only. Upstream engines supply intent, visual concept, emotion/attention data, CSIX-5 skills and truth/continuity locks. VMI evaluates supplied candidates and emits a Canonical Motion Object (CMO). It does not rewrite scripts, duplicate upstream engines, generate video, or modify the protected 14-layer master prompt.

## Integration call
From repository root:

```python
from astra_x.vmi import Candidate, VMIAdapter, VMIRequest

request = VMIRequest(
    shot_id="SHOT_01",
    duration_sec=10,
    intent={"narrative_purpose": "hook", "visual_core": "reveal the question"},
    locks={"medical_accuracy_required": True, "dialogue_locked": True},
    provider_features=["basic_3d", "camera_push"],
    candidates=[
        Candidate(
            candidate_id="reveal_A",
            mechanism="REVEAL",
            camera="SLOW_PUSH",
            style="CLEAN_MEDICAL_3D",
            sound="DIALOGUE_ONLY",
            scores={
                "intent_fit": 90, "emotional_fit": 85, "clarity": 95,
                "medical_safety": 95, "continuity": 80, "feasibility": 90
            }
        )
    ]
)
result = VMIAdapter().evaluate(request)
print(result.status)
print(result.cmo)
```

## Status values
- `SAFE`: candidate passes checks unchanged.
- `ADAPT`: viable with adaptation flags (the calling integration must apply them).
- `BLOCKED`: no viable candidate; do not proceed with selected CMO.

## QA truthfulness
Prompt-level and render-level QA default to `NOT_RUN`. Render QA cannot pass without actual rendered media review.

## Tests
From repository root:
```bash
python -m unittest discover -s astra_x/vmi/tests -v
```

## Current limitations
- Score weights are provisional heuristics, not empirically calibrated.
- Compatibility checks are an initial rule set.
- This is a standalone package. The main ASTRA X runtime and provider execution pipeline are not present in this repository.
- Integration must call this adapter after upstream intent/creative analysis and before KH Shot Engineering / prompt compilation, then consume CMO with Ground Truth checks.
- The protected 14-layer master prompt remains untouched.
