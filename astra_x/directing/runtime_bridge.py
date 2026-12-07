"""Callable ASTRA X bridge for the KH Directing Intelligence stage."""
from typing import Any, Dict
from .engine import DirectingRequest, KHDirectingIntelligence

def run_directing_stage(payload: Dict[str, Any]) -> Dict[str, Any]:
    required=("shot_id","duration_sec","visual_idea","shot_design","locks")
    missing=[k for k in required if k not in payload]
    if missing:
        return {"stage":"KH_DIRECTING_INTELLIGENCE","status":"REJECT","continue_pipeline":False,
                "reason":"MISSING_INPUT:"+",".join(missing),"canonical_directing_object":None}
    request=DirectingRequest(shot_id=payload["shot_id"],duration_sec=payload["duration_sec"],
        visual_idea=payload["visual_idea"],shot_design=payload["shot_design"],locks=payload["locks"],
        continuity_in=payload.get("continuity_in"),continuity_out=payload.get("continuity_out"),
        applicable_groups=payload.get("applicable_groups"),rule_overrides=payload.get("rule_overrides"))
    result=KHDirectingIntelligence().evaluate(request)
    return {"stage":"KH_DIRECTING_INTELLIGENCE","status":result.status,
        "continue_pipeline":result.status=="APPROVE","canonical_directing_object":result.canonical_directing_object,
        "audit":result.audit,"downstream_target":"GT_SHOT_COMPILER" if result.status=="APPROVE" else None,
        "master_prompt_mutation":False,"shot_locked":False}
