"""SQLite-backed persistence for APIE campaign learning."""
from __future__ import annotations
import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Optional, Tuple
from .models import IdeaSeed, LearningDecision, OutcomeObservation

class SQLiteLearningStore:
    """Small durable store; the host chooses the database path and backup policy."""
    def __init__(self, path: str):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self):
        return sqlite3.connect(self.path)

    def _initialize(self):
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS observations (
                observation_key TEXT PRIMARY KEY,
                campaign_id TEXT NOT NULL,
                variant_id TEXT NOT NULL,
                sample_size INTEGER NOT NULL,
                comprehension_rate REAL NOT NULL,
                recall_rate REAL NOT NULL,
                trust_rate REAL NOT NULL,
                collected_at TEXT NOT NULL,
                source TEXT NOT NULL,
                is_baseline INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_observations_campaign
                ON observations(campaign_id, variant_id);
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                campaign_id TEXT NOT NULL,
                variant_id TEXT NOT NULL,
                status TEXT NOT NULL,
                sample_size INTEGER NOT NULL,
                observed_comprehension REAL,
                baseline_comprehension REAL,
                estimated_lift REAL,
                ci_low REAL,
                ci_high REAL,
                rationale TEXT NOT NULL,
                next_step TEXT NOT NULL,
                recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_decisions_lookup
                ON decisions(campaign_id, variant_id, id);
            CREATE TABLE IF NOT EXISTS approved_idea_seeds (
                seed_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                core_insight TEXT NOT NULL,
                audience_need TEXT NOT NULL,
                validated_strength REAL NOT NULL,
                tags_json TEXT NOT NULL,
                provenance_json TEXT NOT NULL,
                approved_by TEXT NOT NULL,
                approved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """)

    def add_observation(self, item: OutcomeObservation):
        raw = "|".join(map(str, (
            item.campaign_id, item.variant_id, item.sample_size,
            item.comprehension_rate, item.recall_rate, item.trust_rate,
            item.collected_at, item.source, item.is_baseline
        )))
        key = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        with self._connect() as db:
            db.execute(
                """INSERT OR IGNORE INTO observations VALUES
                (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (key, item.campaign_id, item.variant_id, item.sample_size,
                 item.comprehension_rate, item.recall_rate, item.trust_rate,
                 item.collected_at, item.source, int(item.is_baseline)),
            )

    def list_observations(self, campaign_id: Optional[str] = None) -> Tuple[OutcomeObservation, ...]:
        with self._connect() as db:
            if campaign_id is None:
                rows = db.execute("SELECT * FROM observations ORDER BY rowid").fetchall()
            else:
                rows = db.execute(
                    "SELECT * FROM observations WHERE campaign_id=? ORDER BY rowid",
                    (campaign_id,),
                ).fetchall()
        return tuple(OutcomeObservation(
            campaign_id=r[1], variant_id=r[2], sample_size=r[3],
            comprehension_rate=r[4], recall_rate=r[5], trust_rate=r[6],
            collected_at=r[7], source=r[8], is_baseline=bool(r[9]),
        ) for r in rows)

    def save_decisions(self, decisions):
        with self._connect() as db:
            for item in decisions:
                low, high = item.confidence_interval or (None, None)
                db.execute(
                    """INSERT INTO decisions
                    (campaign_id, variant_id, status, sample_size, observed_comprehension,
                     baseline_comprehension, estimated_lift, ci_low, ci_high, rationale, next_step)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (item.campaign_id, item.variant_id, item.status, item.sample_size,
                     item.observed_comprehension, item.baseline_comprehension,
                     item.estimated_lift, low, high, item.rationale, item.next_step),
                )

    def latest_decision(self, campaign_id: str, variant_id: str):
        with self._connect() as db:
            row = db.execute(
                """SELECT campaign_id, variant_id, status, sample_size,
                   observed_comprehension, baseline_comprehension, estimated_lift,
                   ci_low, ci_high, rationale, next_step
                   FROM decisions WHERE campaign_id=? AND variant_id=?
                   ORDER BY id DESC LIMIT 1""",
                (campaign_id, variant_id),
            ).fetchone()
        if row is None:
            return None
        interval = (row[7], row[8]) if row[7] is not None and row[8] is not None else None
        return LearningDecision(*row[:7], interval, row[9], row[10], True)

    def approve_idea_seed(self, seed: IdeaSeed, approved_by: str):
        if not approved_by.strip():
            raise ValueError("An explicit approver identity is required.")
        with self._connect() as db:
            db.execute(
                """INSERT OR REPLACE INTO approved_idea_seeds
                (seed_id, title, core_insight, audience_need, validated_strength,
                 tags_json, provenance_json, approved_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (seed.seed_id, seed.title, seed.core_insight, seed.audience_need,
                 seed.validated_strength, json.dumps(seed.tags),
                 json.dumps(seed.provenance), approved_by),
            )

    def approved_idea_seeds(self):
        with self._connect() as db:
            rows = db.execute(
                """SELECT seed_id, title, core_insight, audience_need,
                   validated_strength, tags_json, provenance_json
                   FROM approved_idea_seeds ORDER BY approved_at, seed_id"""
            ).fetchall()
        return tuple(IdeaSeed(
            seed_id=r[0], title=r[1], core_insight=r[2], audience_need=r[3],
            validated_strength=r[4], tags=tuple(json.loads(r[5])),
            provenance=tuple(json.loads(r[6])),
        ) for r in rows)
