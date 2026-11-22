"""ASTRA X runtime bridge for the VMI decision stage.

Host pipeline contract:
    upstream shot context -> run_vmi_stage(payload) -> gate -> KH Shot Engineering

This is a callable runtime stage; it is not yet wired to a host application entry
point because the repository currently has no host runtime implementation.
"""
from __future__ import annotations
from dataclasses import asdict
from typing import Any, Dict

from .adapter import Candidate, VMIAdapter, VMIRequest


def run_vmi_stage(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Accept upstream payload, execute VMI, return a downstream-ready envelope.

    For ADAPT, continuation is held until the host explicitly applies/acknowledges
    adaptation flags. VMI never silently pretends an adaptation was applied.
    """
    required = ("shot_id", "duration_sec", "intent", "candidates")
    missing = [key for key in required if key not in payload]
    if missing:
        return {"stage": "VMI", "status": "BLOCKED", "continue_pipeline": False,
                "reason": "MISSING_INPUT:" + ",".join(missing), "cmo": None}

    candidates = [Candidate(**raw) for raw in payload["candidates"]]
    request = VMIRequest(
        shot_id=payload["shot_id"],
        duration_sec=payload["duration_sec"],
        intent=payload["intent"],
        candidates=candidates,
        locks=payload.get("locks", {}),
        provider_features=payload.get("provider_features", []),
        sequence_profile=payload.get("sequence_profile", {}),
    )
    result = VMIAdapter().evaluate(request)
    return {
        "stage": "VMI",
        "status": result.status,
        "continue_pipeline": result.status == "SAFE",
        "adaptation_ack_required": result.status == "ADAPT",
        "reason": result.reason,
        "selected_candidate": result.selected_candidate,
        "evaluations": result.evaluations,
        "cmo": result.cmo,
        "downstream_target": "KH_SHOT_ENGINEERING" if result.status != "BLOCKED" else None,
        "master_prompt_mutation": False,
    }
