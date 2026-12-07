"""KH Directing Intelligence Engine: deterministic shot-directing runtime."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from .rules import RULES, RULES_BY_ID

SCHEMA_VERSION = "ASTRA_KDIX_CDO_1.0"
GROUPS = ("CAMERA", "FRAME", "LIGHT", "PERFORMANCE", "EDIT", "WORLD")

@dataclass
class DirectingRequest:
    shot_id: str
    duration_sec: float
    visual_idea: Dict[str, Any]
    shot_design: Dict[str, Any]
    locks: Dict[str, Any]
    continuity_in: Optional[Dict[str, Any]] = None
    continuity_out: Optional[Dict[str, Any]] = None
    applicable_groups: Optional[List[str]] = None
    rule_overrides: Optional[Dict[str, str]] = None

@dataclass
class DirectingResult:
    status: str
    canonical_directing_object: Dict[str, Any]
    audit: Dict[str, Any]

def get_path(data: Dict[str, Any], dotted: str) -> Any:
    cur: Any = data
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur: return None
        cur = cur[part]
    return cur

def applies(rule_id: str, design: Dict[str, Any], groups: set[str]) -> bool:
    group = RULES_BY_ID[rule_id]["group"]
    if group not in groups: return False
    if rule_id.startswith("PER-") and design.get("performance", {}).get("face_visibility") in (None, False, "NOT_VISIBLE"):
        return False
    if rule_id.startswith("EDT-") and design.get("single_unbroken_shot") is True:
        return False
    if rule_id == "CAM-03" and design.get("composition", {}).get("foreground_required") is False:
        return False
    return True

def evaluate_rule(rule_id: str, design: Dict[str, Any], locks: Dict[str, Any], override: Optional[str] = None) -> Dict[str, Any]:
    rule = RULES_BY_ID[rule_id]
    value = get_path(design, rule["evidence_path"])
    status = "PASS" if value is not None and value != "" else "NEEDS_DESIGN"
    note = ""
    if rule_id == "WRL-01" and locks.get("clinical_cleanliness_locked") and value not in (None, "NONE", "CONTROLLED_NON_CLINICAL_ONLY"):
        status, note = "BLOCK", "CLINICAL_CLEANLINESS_LOCK_CONFLICT"
    if rule_id == "PER-04" and locks.get("identity_locked") and design.get("performance", {}).get("identity_change"):
        status, note = "BLOCK", "IDENTITY_LOCK_CONFLICT"
    if rule_id == "EDT-02" and locks.get("dialogue_locked") and design.get("editing", {}).get("dialogue_rewrite"):
        status, note = "BLOCK", "LOCKED_DIALOGUE_MUTATION"
    if override:
        if override not in {"PASS","NEEDS_DESIGN","NOT_APPLICABLE","BLOCK"}: raise ValueError(f"Invalid override: {override}")
        if status != "BLOCK": status = override
    return {"rule_id":rule_id,"group":rule["group"],"name":rule["name"],"status":status,
            "severity":rule["severity"],"evidence_path":rule["evidence_path"],"evidence":value,"note":note}

class KHDirectingIntelligence:
    def evaluate(self, request: DirectingRequest) -> DirectingResult:
        if not request.shot_id.strip() or request.duration_sec <= 0: raise ValueError("shot_id and positive duration_sec required")
        if not request.visual_idea or not request.shot_design: raise ValueError("visual_idea and shot_design are required; engine will not invent them")
        groups=set(request.applicable_groups or GROUPS)
        if groups-set(GROUPS): raise ValueError(f"Unknown groups: {sorted(groups-set(GROUPS))}")
        checks=[]
        for rule in RULES:
            rid=rule["id"]
            if not applies(rid,request.shot_design,groups):
                checks.append({"rule_id":rid,"group":rule["group"],"name":rule["name"],"status":"NOT_APPLICABLE",
                               "severity":rule["severity"],"evidence_path":rule["evidence_path"],"evidence":None,"note":"Context gate"})
            else:
                checks.append(evaluate_rule(rid,request.shot_design,request.locks,(request.rule_overrides or {}).get(rid)))
        blocked=[x for x in checks if x["status"]=="BLOCK"]
        gaps=[x for x in checks if x["status"]=="NEEDS_DESIGN"]
        applicable=[x for x in checks if x["status"]!="NOT_APPLICABLE"]
        status="REJECT" if blocked else ("MODIFY" if gaps else "APPROVE")
        design=request.shot_design
        cdo={
          "schema_version":SCHEMA_VERSION,"shot_id":request.shot_id,"duration_sec":request.duration_sec,
          "visual_idea_ref":request.visual_idea,"directing_plan":design,
          "camera_psychology":design.get("camera",{}),"attention_architecture":design.get("attention",{}),
          "performance_direction":design.get("performance",{}),"lighting_direction":design.get("lighting",{}),
          "world_and_continuity":{"world":design.get("world",{}),"continuity":design.get("continuity",{}),
             "continuity_in":request.continuity_in or {},"continuity_out":request.continuity_out or {}},
          "edit_and_sound_direction":design.get("editing",{}),"locks":request.locks,
          "master_integration":{"mode":"ADDITIVE_OVERLAY","protected_master":"MONTAGE_REELS_AI_vNEXT_14_LAYER",
             "mutates_original_layers":False,"application":"Map onto relevant existing layer fields; never replace, renumber, or shorten the 14 layers."},
          "render_claims":{"generated":False,"render_inspection":"NOT_RUN","medical_validation":"PENDING_GROUND_TRUTH"}
        }
        audit={"engine":"KH_DIRECTING_INTELLIGENCE","version":"1.0.0","status":status,"rules_total":24,
          "rules_applicable":len(applicable),"passed":sum(x["status"]=="PASS" for x in checks),
          "needs_design":len(gaps),"blocked":len(blocked),"not_applicable":sum(x["status"]=="NOT_APPLICABLE" for x in checks),
          "evaluations":checks,"blocking_reasons":[x["note"] or x["rule_id"] for x in blocked],
          "required_changes":[x["rule_id"] for x in gaps],"generation_allowed":status=="APPROVE",
          "note":"APPROVE confirms directing-spec completeness only; not medical approval, render approval, or SHOT STATUS LOCKED."}
        return DirectingResult(status,cdo,audit)
