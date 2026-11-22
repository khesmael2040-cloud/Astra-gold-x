# Astra-gold-x

ASTRA X engineering modules are being added incrementally. Current isolated module:

- **VMI Visual Motion Intelligence:** `astra_x/vmi/` — standalone candidate-decision adapter and runtime bridge. See [VMI README](astra_x/vmi/README.md).

VMI is a decision stage, not a video renderer or a replacement for existing engines. The main ASTRA X host runtime is not included in this repository yet, so this module is callable but not host-wired.
