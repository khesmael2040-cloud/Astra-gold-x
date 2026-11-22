import unittest
from astra_x.vmi.adapter import Candidate, VMIAdapter, VMIRequest, evaluate_candidate, score_candidate

SCORES = {"intent_fit": 90, "emotional_fit": 80, "clarity": 90,
          "medical_safety": 95, "continuity": 80, "feasibility": 90}

class VMITests(unittest.TestCase):
    def candidate(self, cid, **kwargs):
        return Candidate(cid, "REVEAL", scores=dict(SCORES), **kwargs)

    def test_weighted_score(self):
        self.assertGreater(score_candidate(self.candidate("a")), 80)

    def test_select_highest_viable(self):
        a = self.candidate("a", scores={k: 70 for k in SCORES})
        b = self.candidate("b", scores={k: 95 for k in SCORES})
        req = VMIRequest("S1", 10, {"visual_core": "reveal"}, [a, b])
        self.assertEqual(VMIAdapter().evaluate(req).selected_candidate["candidate_id"], "b")

    def test_medical_hard_gate(self):
        c = self.candidate("unsafe", scores={**SCORES, "medical_safety": 20})
        self.assertEqual(evaluate_candidate(c, {"medical_accuracy_required": True})["status"], "BLOCK")

    def test_dialogue_lock_adapts_sound(self):
        c = self.candidate("sound", sound="MUSIC_HEAVY")
        self.assertEqual(evaluate_candidate(c, {"dialogue_locked": True})["status"], "ADAPT")

    def test_missing_provider_feature_adapts(self):
        c = self.candidate("feature", requires_features=["shader_x"])
        self.assertEqual(evaluate_candidate(c, {})["status"], "ADAPT")

    def test_all_blocked(self):
        c = self.candidate("blocked", conflicts=["MEDICAL_LOCK"])
        res = VMIAdapter().evaluate(VMIRequest("S1", 10, {"core": "x"}, [c]))
        self.assertEqual(res.status, "BLOCKED")
        self.assertIsNone(res.cmo)

    def test_render_qa_never_falsely_passes(self):
        c = self.candidate("ok")
        res = VMIAdapter().evaluate(VMIRequest("S1", 10, {"core": "x"}, [c]))
        self.assertEqual(res.cmo["qa"]["render_audit"], "NOT_RUN")

    def test_invalid_score_rejected(self):
        c = self.candidate("bad", scores={"intent_fit": 101})
        with self.assertRaises(ValueError):
            score_candidate(c)

    def test_no_candidates_block(self):
        res = VMIAdapter().evaluate(VMIRequest("S1", 10, {"core": "x"}, []))
        self.assertEqual(res.reason, "NO_CANDIDATES")

    def test_invalid_request_rejected(self):
        with self.assertRaises(ValueError):
            VMIAdapter().evaluate(VMIRequest("", 0, {}, []))

if __name__ == "__main__":
    unittest.main()
