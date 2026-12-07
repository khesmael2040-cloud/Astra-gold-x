# KH Directing Intelligence Engine (KDIX) v1.0

**Status:** standalone callable runtime layer; not host-wired until an ASTRA X host entry point is supplied and connected.

KDIX converts an engineered shot design into an auditable Canonical Directing Object (CDO). It operationalizes 24 rules across Camera, Frame, Light, Performance, Edit, and World. It is a decision/audit layer—not a prompt generator, renderer, medical validator, or replacement for VMI, KH Shot Engineering, Ground Truth, GT Shot Compiler, or VPEO-X.

## Pipeline placement

`Script & Narrative Lock → Visual Idea Engineering → CSIX-5 → VMI → Canonical Shot Object → KH Shot Engineering / original 14-layer master → KDIX → GT Shot Compiler → VPEO-X → Preflight → Generation → Inspection → Patch`

KDIX consumes the shot design after KH Shot Engineering has produced the full 14-layer mapping. `APPROVE` proceeds to GT Shot Compiler; `MODIFY` returns targeted changes to KH Shot Engineering; `REJECT` stops and escalates to ASTRA X. The original 14-layer master remains unchanged. KDIX is an additive directing overlay mapped to relevant existing layer fields.

## Runtime

```python
from astra_x.directing import run_directing_stage

result = run_directing_stage({
    "shot_id": "SHOT_01",
    "duration_sec": 9,
    "visual_idea": {"core": "approved one-sentence visual idea"},
    "shot_design": {
        "camera": {"movement": "MOTIVATED_DOLLY", "axis": "SCREEN_LEFT_TO_RIGHT", "behavior": "SUPPORTED_DOLLY"},
        "composition": {"focus": "PRIMARY_SUBJECT", "scale_intent": "INTIMATE_MEDIUM", "foreground": "MOTIVATED_OCCLUDER"},
        "attention": {"primary_leader": "ONE_DOMINANT_EVENT"},
        "lighting": {"key_source": "SOFT_TOP_LEFT", "change_motivation": "REVEAL_BEAT", "shadow_intent": "FORM_DEPTH"},
        "performance": {"face_visibility": "VISIBLE", "blink_behavior": "NATURAL_NON_LOOPING", "speech_timing": "NATURAL_BREATH", "physical_task": "GROUNDED_ACTION", "specificity": "RESTRAINED"},
        "editing": {"pre_event_handle_sec": 0.3, "post_line_handle_sec": 0.5, "sound_transition": "MOTIVATED_PRELAP", "transition_motivation": "MATCH_ACTION"},
        "world": {"imperfection_policy": "CONTROLLED_NON_CLINICAL_ONLY", "wardrobe_prop_state": "CONTINUOUS", "background_motion": "SUBORDINATE"},
        "continuity": {"cut_anchor": "CENTER_RIGHT", "lighting_signature": "SOFT_TOP_LEFT", "world_signature": "SAME_SET"}
    },
    "locks": {"identity_locked": True, "dialogue_locked": True, "clinical_cleanliness_locked": True, "medical_accuracy_required": True}
})
```

## Decisions

- `APPROVE`: all applicable directing checks have explicit evidence. This is not medical approval, render approval, VPEO-X approval, or `SHOT STATUS LOCKED`.
- `MODIFY`: required directing details are missing; return to KH Shot Engineering and do not generate.
- `REJECT`: a hard lock conflict exists; stop and escalate.
- `NOT_APPLICABLE`: a contextual rule does not apply (e.g. facial performance when no face is visible, edit rules in a single unbroken shot).

## Rule and safety policy

All 24 rules are in `rules.py`. Applicability is contextual. Overrides may tighten checks but cannot weaken a safety block. Clinical cleanliness, medical truth, identity, dialogue, and continuity locks take precedence over cinematic embellishment.

## Tests

```bash
python -m unittest discover -s astra_x/directing/tests -v
```

## Integration boundary

This repository contains VMI as a standalone callable module but does not contain the ASTRA X host runtime. KDIX is callable through `run_directing_stage`; host wiring remains a separate task. The original 14-layer master source was not present in this repository, so KDIX supplies a non-destructive mapping addendum and does not recreate or rewrite the master.
