import tempfile
import unittest
from pathlib import Path
from astra_x.apie.adapters import register_existing_adapters
from astra_x.apie.adaptive import AdaptiveLearningService
from astra_x.apie.ethics import EthicsGate, StrategyReview
from astra_x.apie.ideas import IdeaGenerator
from astra_x.apie.learning import LearningEngine
from astra_x.apie.models import APIERequest, EvidenceItem, IdeaSeed, OutcomeObservation
from astra_x.apie.registry import EngineDescriptor, EngineRegistry
from astra_x.apie.runtime import APIEOrchestrator
from astra_x.apie.store import SQLiteLearningStore

class FakeProvider:
    provider_id = "fixture"
    def search(self, query):
        return [
            EvidenceItem("e1", "source-a", "Public source A", "Audience asks about clarity", "audience", "2026-12-01", confidence=.9),
            EvidenceItem("e2", "source-b", "Public source B", "Market demand is shifting", "market", "2026-12-02", confidence=.8),
            EvidenceItem("e3", "source-c", "Competitor public page", "Competitor emphasizes education", "competitor", "2026-12-03", confidence=.85),
        ]

class APIETests(unittest.TestCase):
    def test_registry_selects_by_capability_and_prevents_overwrite(self):
        r = EngineRegistry()
        r.register(EngineDescriptor("audience-v1", frozenset({"audience_analysis"}), lambda p: {"confidence": .8}))
        self.assertEqual([x.engine_id for x in r.select(["audience_analysis"])], ["audience-v1"])
        with self.assertRaises(ValueError):
            r.register(EngineDescriptor("audience-v1", frozenset({"other"}), lambda p: {}))

    def test_existing_astra_adapters_are_only_registered_when_supplied(self):
        r = EngineRegistry()
        registered = register_existing_adapters(r, {
            "KVT-I": lambda p: {"observed_facts": ["Market evidence adapter"]},
            "PIG-X": lambda p: {"risks": ["Integrity review"]},
            "UNKNOWN": lambda p: {},
        })
        self.assertEqual(registered, ("KVT-I", "PIG-X"))
        self.assertIn("market_analysis", r.discover()[0].capabilities)

    def test_research_and_missing_adapter_coverage(self):
        r = EngineRegistry()
        r.register(EngineDescriptor("audience-v1", frozenset({"audience_analysis"}), lambda p: {"observed_facts": ["Reviewed"]}))
        req = APIERequest("p1", "improve understanding", "topic", "new learners", "Egypt", competitors=("Brand A",))
        report = APIEOrchestrator(r, [FakeProvider()]).run(req)
        self.assertEqual(len(report.research_evidence), 3)
        self.assertEqual(report.coverage["competitor_signals"], 1)
        self.assertIn("market_analysis", report.missing_capabilities)
        self.assertEqual(report.status, "PARTIAL_REVIEW")

    def test_learning_holds_small_samples(self):
        engine = LearningEngine(min_sample_size=30)
        rows = [OutcomeObservation("c1", "baseline", 10, .6, is_baseline=True),
                OutcomeObservation("c1", "variant", 10, .9)]
        decisions = {x.variant_id: x for x in engine.evaluate(rows)}
        self.assertEqual(decisions["variant"].status, "HOLD_INSUFFICIENT_SAMPLE")
        self.assertTrue(decisions["variant"].human_approval_required)

    def test_learning_requires_recall_and_trust_metrics(self):
        engine = LearningEngine(min_sample_size=30)
        rows = [OutcomeObservation("c1", "baseline", 1000, .55, is_baseline=True),
                OutcomeObservation("c1", "variant", 1000, .75)]
        decisions = {x.variant_id: x for x in engine.evaluate(rows)}
        self.assertEqual(decisions["variant"].status, "HOLD_MISSING_GUARDRAILS")

    def test_learning_marks_clear_comprehension_lift(self):
        engine = LearningEngine(min_sample_size=30, min_lift=.03)
        rows = [OutcomeObservation("c1", "baseline", 1000, .55, recall_rate=.7, trust_rate=.8, is_baseline=True),
                OutcomeObservation("c1", "variant", 1000, .75, recall_rate=.72, trust_rate=.81)]
        decisions = {x.variant_id: x for x in engine.evaluate(rows)}
        self.assertEqual(decisions["variant"].status, "SCALE_CANDIDATE")

    def test_learning_holds_when_recall_or_trust_drops(self):
        engine = LearningEngine(min_sample_size=30)
        rows = [OutcomeObservation("c1", "baseline", 1000, .55, recall_rate=.8, trust_rate=.8, is_baseline=True),
                OutcomeObservation("c1", "variant", 1000, .75, recall_rate=.6, trust_rate=.8)]
        decisions = {x.variant_id: x for x in engine.evaluate(rows)}
        self.assertEqual(decisions["variant"].status, "HOLD_GUARDRAIL_REGRESSION")

    def test_sqlite_learning_loop_persists_and_requires_approval(self):
        with tempfile.TemporaryDirectory() as folder:
            store = SQLiteLearningStore(str(Path(folder) / "apie.sqlite3"))
            service = AdaptiveLearningService(store, LearningEngine(min_sample_size=30))
            baseline = OutcomeObservation("campaign-1", "baseline", 1000, .55, recall_rate=.7, trust_rate=.8, is_baseline=True)
            variant = OutcomeObservation("campaign-1", "variant-a", 1000, .75, recall_rate=.72, trust_rate=.81)
            service.record_and_evaluate(baseline)
            decisions = service.record_and_evaluate(variant)
            self.assertEqual({x.variant_id:x.status for x in decisions}["variant-a"], "SCALE_CANDIDATE")
            with self.assertRaises(PermissionError):
                service.approve_successful_pattern("campaign-1", "variant-a", "seed-1", "Clear explanation",
                    "A clearer explanation improves understanding", "learners", "reviewer")
            service.approve_successful_pattern("campaign-1", "variant-a", "seed-1", "Clear explanation",
                "A clearer explanation improves understanding", "learners", "reviewer", human_approved=True)
            self.assertEqual(len(store.approved_idea_seeds()), 1)
            self.assertGreater(len(service.generate_from_approved_patterns()), 0)

    def test_ideas_only_expand_validated_seeds(self):
        seeds = [IdeaSeed("good", "Why clarity matters", "Clarity improves comprehension", "understand a decision", .9, provenance=("study-1",)),
                 IdeaSeed("weak", "Weak claim", "Unverified claim", "attention", .2)]
        ideas = IdeaGenerator().generate(seeds, limit_per_seed=3)
        self.assertEqual(len(ideas), 3)
        self.assertTrue(all(x.derived_from == "good" for x in ideas))

    def test_ethics_gate_blocks_coercion(self):
        result = EthicsGate().review(StrategyReview(True, True, coercive_or_deceptive_tactics=True))
        self.assertFalse(result.approved)
        self.assertTrue(result.blockers)

if __name__ == "__main__":
    unittest.main()
