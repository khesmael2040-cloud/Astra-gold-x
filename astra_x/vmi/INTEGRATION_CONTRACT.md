# VMI Runtime Integration Contract

## Runtime placement
ASTRA X should call VMI after upstream script/emotion/visual idea/CSIX-5 decisions are available and before KH Shot Engineering assembles the execution prompt.

## Required inputs
- Stable shot ID and duration.
- Non-empty intent object from upstream engines.
- Candidate list produced by upstream creative synthesis or manually prepared pilot data.
- Ground Truth locks (medical accuracy, identity, dialogue, continuity).
- Provider feature set when known.
- Optional sequence profile.

## Output consumption
- If result status is BLOCKED, stop and escalate to ASTRA X Executive Control.
- If SAFE, consume CMO as selected.
- If ADAPT, apply the listed adaptation flags before prompt assembly; do not silently claim they were applied.
- Preserve input locks. CMO cannot override the protected 14-layer master prompt.
- Render QA stays NOT_RUN until generated output is inspected.

## Explicit integration gap
This repository currently contains only a minimal README at its root. This package is an added module, not a wired application runtime. Wiring requires the actual ASTRA X host entry point and upstream/downstream interface modules.
