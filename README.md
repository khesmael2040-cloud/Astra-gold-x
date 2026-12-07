# Astra-gold-x

ASTRA X engineering modules are being added incrementally. Current isolated modules:

- **VMI Visual Motion Intelligence:** `astra_x/vmi/` — standalone candidate-decision adapter and runtime bridge. See [VMI README](astra_x/vmi/README.md).
- **KH Directing Intelligence Engine (KDIX):** `astra_x/directing/` — standalone directing-decision runtime with 24 contextual rules, Canonical Directing Object, audit gates, and tests. See [KDIX README](astra_x/directing/README.md) and the [MONTAGE 14-layer additive integration contract](MONTAGE_14_LAYER_ADDENDUM.md).

VMI and KDIX are callable standalone decision modules, not video renderers. The main ASTRA X host runtime is not included in this repository yet, so neither module is host-wired. The original MONTAGE 14-layer master is protected and is not stored/recreated in this repository.
