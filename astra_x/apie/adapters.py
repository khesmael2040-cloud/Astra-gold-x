"""Capability mappings for existing ASTRA / BRAIN-X engines.

Only adapters supplied by the host are registered. This file does not instantiate
or claim that any external engine is connected.
"""
from .registry import EngineDescriptor, EngineRegistry

EXISTING_ENGINE_CAPABILITIES = {
    "KVT-I": {"market_analysis", "competitor_analysis", "trend_detection", "evidence_discovery"},
    "Discovery Adapter": {"market_analysis", "competitor_analysis", "audience_analysis", "trend_detection"},
    "BPA-X": {"audience_analysis", "behavioral_science"},
    "PSI-X": {"cognitive_analysis", "emotional_context"},
    "FRI-X": {"audience_analysis", "behavioral_science"},
    "APM-X": {"audience_analysis", "behavioral_science", "memory_learning"},
    "RFLE-X": {"memory_learning", "campaign_learning"},
    "EIRE-X": {"narrative_design", "ethical_communication"},
    "V²TE-X": {"narrative_design", "communication_design", "attention_design"},
    "SCI-X": {"narrative_design", "meaning_architecture", "memory_learning"},
    "SAI-X": {"audience_analysis", "behavioral_science"},
    "BSGE-X": {"communication_design", "campaign_strategy"},
    "FSI-X": {"ethical_review", "audience_safety"},
    "DPI-X": {"ethical_review", "manipulation_detection"},
    "FMPD-X": {"ethical_review", "manipulation_detection"},
    "RPDE-X": {"behavioral_science", "ethical_review"},
    "PIG-X": {"ethical_review"},
    "EIG-X": {"ethical_review"},
    "EDIS-X": {"emotional_context", "behavioral_science"},
    "MAE-X": {"emotional_context", "behavioral_science"},
    "AACE-X": {"behavioral_science", "campaign_strategy"},
    "CEI-X": {"campaign_strategy", "campaign_learning"},
    "EFC-X": {"campaign_learning", "memory_learning"},
    "EAI-X": {"orchestration", "synthesis"},
}

def register_existing_adapters(registry: EngineRegistry, adapters):
    """Register only explicitly supplied callable adapters; never invent runtimes."""
    registered = []
    for engine_id, execute in adapters.items():
        if engine_id not in EXISTING_ENGINE_CAPABILITIES:
            continue
        if not callable(execute):
            raise TypeError(f"Adapter for {engine_id} must be callable.")
        registry.register(EngineDescriptor(
            engine_id=engine_id,
            capabilities=frozenset(EXISTING_ENGINE_CAPABILITIES[engine_id]),
            execute=execute,
            source="existing-astra-engine-adapter",
        ))
        registered.append(engine_id)
    return tuple(registered)
