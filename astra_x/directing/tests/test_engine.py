import unittest
from astra_x.directing import DirectingRequest, KHDirectingIntelligence, RULES, run_directing_stage

DESIGN={
 "camera":{"movement":"MOTIVATED_DOLLY","axis":"SCREEN_LEFT_TO_RIGHT","behavior":"SUPPORTED_DOLLY"},
 "composition":{"foreground":"MOTIVATED_OCCLUDER","foreground_required":True,"focus":"PRIMARY_SUBJECT","scale_intent":"INTIMATE_MEDIUM"},
 "attention":{"primary_leader":"ONE_DOMINANT_EVENT"},
 "lighting":{"key_source":"SOFT_TOP_LEFT","change_motivation":"REVEAL_BEAT","shadow_intent":"FORM_DEPTH"},
 "performance":{"face_visibility":"VISIBLE","blink_behavior":"NATURAL_NON_LOOPING","speech_timing":"NATURAL_BREATH","physical_task":"GROUNDED_ACTION","specificity":"RESTRAINED"},
 "editing":{"pre_event_handle_sec":0.3,"post_line_handle_sec":0.5,"sound_transition":"MOTIVATED_PRELAP","transition_motivation":"MATCH_ACTION"},
 "world":{"imperfection_policy":"CONTROLLED_NON_CLINICAL_ONLY","wardrobe_prop_state":"CONTINUOUS","background_motion":"SUBORDINATE"},
 "continuity":{"cut_anchor":"CENTER_RIGHT","lighting_signature":"SOFT_TOP_LEFT","world_signature":"SAME_SET"},
 "single_unbroken_shot":False}
LOCKS={"identity_locked":True,"dialogue_locked":True,"clinical_cleanliness_locked":True,"medical_accuracy_required":True}
class DirectingEngineTests(unittest.TestCase):
 def req(self,design=None,**kwargs): return DirectingRequest("SHOT_01",9,{"core":"approved visual idea"},design or DESIGN,LOCKS,**kwargs)
 def test_exactly_24_rules(self): self.assertEqual(len(RULES),24)
 def test_complete_design_approves_directing_spec_only(self):
  r=KHDirectingIntelligence().evaluate(self.req()); self.assertEqual(r.status,"APPROVE")
  self.assertEqual(r.canonical_directing_object["render_claims"]["render_inspection"],"NOT_RUN")
 def test_missing_design_requires_modify(self):
  d={**DESIGN,"camera":{"movement":"SLOW_PUSH"}}
  self.assertEqual(KHDirectingIntelligence().evaluate(self.req(d)).status,"MODIFY")
 def test_clinical_cleanliness_conflict_rejects(self):
  d={**DESIGN,"world":{"imperfection_policy":"DIRTY_BLOOD_SPLATTER"}}
  self.assertEqual(KHDirectingIntelligence().evaluate(self.req(d)).status,"REJECT")
 def test_hidden_face_makes_performance_rules_not_applicable(self):
  d={**DESIGN,"performance":{"face_visibility":"NOT_VISIBLE"}}
  r=KHDirectingIntelligence().evaluate(self.req(d))
  self.assertTrue(all(x["status"]=="NOT_APPLICABLE" for x in r.audit["evaluations"] if x["group"]=="PERFORMANCE"))
 def test_unbroken_shot_makes_edit_rules_not_applicable(self):
  d={**DESIGN,"single_unbroken_shot":True}; r=KHDirectingIntelligence().evaluate(self.req(d))
  self.assertTrue(all(x["status"]=="NOT_APPLICABLE" for x in r.audit["evaluations"] if x["group"]=="EDIT"))
 def test_original_master_is_immutable(self):
  r=KHDirectingIntelligence().evaluate(self.req())
  self.assertFalse(r.canonical_directing_object["master_integration"]["mutates_original_layers"])
 def test_bridge_missing_inputs_block(self): self.assertFalse(run_directing_stage({"shot_id":"S1"})["continue_pipeline"])
 def test_no_shot_locked_claim(self):
  p={"shot_id":"S1","duration_sec":9,"visual_idea":{"core":"x"},"shot_design":DESIGN,"locks":LOCKS}
  self.assertFalse(run_directing_stage(p)["shot_locked"])
if __name__=="__main__": unittest.main()
