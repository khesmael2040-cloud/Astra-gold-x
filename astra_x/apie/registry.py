"""Capability-based adapter registry for existing ASTRA specialist engines."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, Mapping
from .models import EngineFinding

EngineCallable = Callable[[Mapping[str, Any]], Any]

@dataclass(frozen=True)
class EngineDescriptor:
    engine_id: str
    capabilities: frozenset[str]
    execute: EngineCallable
    priority: int = 50
    enabled: bool = True
    source: str = "external-adapter"

class EngineRegistry:
    """Registers adapters; never clones or silently replaces specialist engines."""
    def __init__(self):
        self._engines: Dict[str, EngineDescriptor] = {}

    def register(self, descriptor: EngineDescriptor):
        if not descriptor.engine_id.strip():
            raise ValueError("engine_id is required.")
        if descriptor.engine_id in self._engines:
            raise ValueError(f"Engine {descriptor.engine_id!r} already exists; silent overwrite is forbidden.")
        self._engines[descriptor.engine_id] = descriptor

    def discover(self):
        return tuple(sorted((x for x in self._engines.values() if x.enabled),
                            key=lambda x: (x.priority, x.engine_id)))

    def select(self, required_capabilities: Iterable[str]):
        required = set(required_capabilities)
        if not required:
            return ()
        return tuple(x for x in self.discover() if x.capabilities.intersection(required))

    def run(self, descriptor: EngineDescriptor, payload: Mapping[str, Any]) -> EngineFinding:
        raw = descriptor.execute(payload)
        if isinstance(raw, EngineFinding):
            return raw
        if not isinstance(raw, Mapping):
            raise TypeError(f"{descriptor.engine_id} must return EngineFinding or a mapping.")
        return EngineFinding(
            engine_id=str(raw.get("engine_id", descriptor.engine_id)),
            capabilities=tuple(raw.get("capabilities", sorted(descriptor.capabilities))),
            observed_facts=tuple(raw.get("observed_facts", ())),
            hypotheses=tuple(raw.get("hypotheses", ())),
            evidence_strength=str(raw.get("evidence_strength", "unknown")),
            alternatives=tuple(raw.get("alternatives", ())),
            risks=tuple(raw.get("risks", ())),
            recommendation=str(raw.get("recommendation", "")),
            confidence=float(raw.get("confidence", 0.0)),
            provenance=tuple(raw.get("provenance", ())),
            status=str(raw.get("status", "complete")),
        )
