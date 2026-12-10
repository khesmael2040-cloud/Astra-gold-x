"""Closed-loop learning service connecting outcomes to validated idea seeds."""
from __future__ import annotations
from .ideas import IdeaGenerator
from .learning import LearningEngine
from .models import IdeaSeed, OutcomeObservation
from .store import SQLiteLearningStore

class AdaptiveLearningService:
    def __init__(self, store: SQLiteLearningStore, learner: LearningEngine | None = None):
        self.store = store
        self.learner = learner or LearningEngine()

    def record_and_evaluate(self, observation: OutcomeObservation):
        self.store.add_observation(observation)
        decisions = self.learner.evaluate(self.store.list_observations(observation.campaign_id))
        self.store.save_decisions(decisions)
        return decisions

    def approve_successful_pattern(
        self, campaign_id: str, variant_id: str, seed_id: str, title: str,
        core_insight: str, audience_need: str, approved_by: str,
        tags=(), provenance=(), human_approved: bool = False,
    ) -> IdeaSeed:
        if not human_approved:
            raise PermissionError("Human approval is required before promoting a winning pattern.")
        decision = self.store.latest_decision(campaign_id, variant_id)
        if decision is None or decision.status != "SCALE_CANDIDATE":
            raise ValueError("Only a measured SCALE_CANDIDATE can become a reusable idea seed.")
        if not approved_by.strip():
            raise ValueError("approved_by is required.")
        lift = max(0.0, decision.estimated_lift or 0.0)
        strength = min(0.95, max(0.60, 0.65 + lift * 1.5))
        seed = IdeaSeed(seed_id, title, core_insight, audience_need,
                        strength, tuple(tags), tuple(provenance))
        self.store.approve_idea_seed(seed, approved_by)
        return seed

    def generate_from_approved_patterns(self, generator: IdeaGenerator | None = None):
        return (generator or IdeaGenerator()).generate(self.store.approved_idea_seeds())
