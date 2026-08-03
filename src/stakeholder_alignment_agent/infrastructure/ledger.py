from __future__ import annotations

import hashlib
import json
import secrets
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from stakeholder_alignment_agent.domain.enums import AnalysisStatus, ReviewAction
from stakeholder_alignment_agent.domain.models import AlignmentAnalysis
from stakeholder_alignment_agent.domain.review import DecisionRecord, ReviewCommand, ReviewToken


class LedgerError(ValueError):
    """Base class for local ledger integrity and state errors."""


class ReplayError(LedgerError):
    """Raised when a review nonce is reused or unknown."""


class StaleReviewError(LedgerError):
    """Raised when a command is not bound to current analysis evidence."""


def canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def payload_digest(payload: Any) -> str:
    return hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest()


class SQLiteLedger:
    def __init__(self, path: Path) -> None:
        requested_path = path.expanduser()
        if requested_path.is_symlink():
            raise LedgerError("ledger path cannot be a symlink")
        requested_path.parent.mkdir(parents=True, exist_ok=True)
        self.path = requested_path.resolve()
        self._initialize()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
        finally:
            connection.close()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                PRAGMA journal_mode = WAL;
                CREATE TABLE IF NOT EXISTS runs (
                    run_id TEXT PRIMARY KEY,
                    analysis_json TEXT NOT NULL,
                    analysis_digest TEXT NOT NULL,
                    artifact_digest TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS review_tokens (
                    nonce TEXT PRIMARY KEY,
                    run_id TEXT NOT NULL REFERENCES runs(run_id),
                    artifact_digest TEXT NOT NULL,
                    analysis_digest TEXT NOT NULL,
                    issued_at TEXT NOT NULL,
                    used_at TEXT
                );
                CREATE TABLE IF NOT EXISTS decisions (
                    run_id TEXT PRIMARY KEY REFERENCES runs(run_id),
                    decision_json TEXT NOT NULL,
                    decision_digest TEXT NOT NULL,
                    recorded_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS events (
                    sequence INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor_id TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    previous_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                );
                """
            )

    def _append_event(
        self,
        connection: sqlite3.Connection,
        *,
        run_id: str,
        event_type: str,
        actor_id: str,
        payload: dict[str, Any],
        created_at: datetime,
    ) -> None:
        row = connection.execute(
            "SELECT event_hash FROM events ORDER BY sequence DESC LIMIT 1"
        ).fetchone()
        previous_hash = str(row["event_hash"]) if row else "0" * 64
        material = {
            "run_id": run_id,
            "event_type": event_type,
            "actor_id": actor_id,
            "payload": payload,
            "previous_hash": previous_hash,
            "created_at": created_at.isoformat(),
        }
        event_hash = payload_digest(material)
        connection.execute(
            """
            INSERT INTO events(
                run_id, event_type, actor_id, payload_json,
                previous_hash, event_hash, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                event_type,
                actor_id,
                canonical_json(payload),
                previous_hash,
                event_hash,
                created_at.isoformat(),
            ),
        )

    def save_analysis(self, analysis: AlignmentAnalysis) -> str:
        payload = analysis.model_dump(mode="json")
        digest = payload_digest(payload)
        with self._connect() as connection:
            try:
                connection.execute("BEGIN IMMEDIATE")
                connection.execute(
                    """
                    INSERT INTO runs(
                        run_id, analysis_json, analysis_digest,
                        artifact_digest, status, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        analysis.run_id,
                        canonical_json(payload),
                        digest,
                        analysis.artifact_digest,
                        analysis.status.value,
                        analysis.created_at.isoformat(),
                    ),
                )
                self._append_event(
                    connection,
                    run_id=analysis.run_id,
                    event_type="ANALYSIS_CREATED",
                    actor_id="SYSTEM",
                    payload={
                        "analysis_digest": digest,
                        "artifact_digest": analysis.artifact_digest,
                    },
                    created_at=analysis.created_at,
                )
                connection.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                connection.execute("ROLLBACK")
                raise LedgerError(f"run already exists: {analysis.run_id}") from exc
        return digest

    def load_analysis(self, run_id: str) -> tuple[AlignmentAnalysis, str, AnalysisStatus]:
        with self._connect() as connection:
            row = connection.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
        if row is None:
            raise LedgerError(f"run not found: {run_id}")
        analysis = AlignmentAnalysis.model_validate_json(row["analysis_json"])
        digest = payload_digest(analysis.model_dump(mode="json"))
        if digest != row["analysis_digest"]:
            raise LedgerError("stored analysis digest mismatch")
        return analysis, digest, AnalysisStatus(row["status"])

    def issue_review_token(
        self, run_id: str, *, nonce: str | None = None, issued_at: datetime | None = None
    ) -> ReviewToken:
        analysis, digest, status = self.load_analysis(run_id)
        if status != AnalysisStatus.AWAITING_HUMAN_REVIEW:
            raise LedgerError(f"run is not awaiting review: {status.value}")
        now = issued_at or datetime.now(UTC)
        value = nonce or secrets.token_urlsafe(32)
        token = ReviewToken(
            run_id=run_id,
            nonce=value,
            artifact_digest=analysis.artifact_digest,
            analysis_digest=digest,
            issued_at=now,
        )
        with self._connect() as connection:
            try:
                connection.execute(
                    """
                    INSERT INTO review_tokens(
                        nonce, run_id, artifact_digest, analysis_digest, issued_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (value, run_id, analysis.artifact_digest, digest, now.isoformat()),
                )
            except sqlite3.IntegrityError as exc:
                raise ReplayError("review nonce already exists") from exc
        return token

    def apply_review(
        self,
        command: ReviewCommand,
        *,
        reviewed_at: datetime | None = None,
    ) -> AnalysisStatus:
        now = reviewed_at or datetime.now(UTC)
        next_status = {
            ReviewAction.CONFIRM: AnalysisStatus.CONFIRMED,
            ReviewAction.REQUEST_REVISION: AnalysisStatus.REVISION_REQUESTED,
            ReviewAction.REJECT: AnalysisStatus.REJECTED,
        }[command.action]
        with self._connect() as connection:
            try:
                connection.execute("BEGIN IMMEDIATE")
                run = connection.execute(
                    "SELECT * FROM runs WHERE run_id = ?", (command.run_id,)
                ).fetchone()
                if run is None:
                    raise LedgerError(f"run not found: {command.run_id}")
                token = connection.execute(
                    "SELECT * FROM review_tokens WHERE nonce = ? AND run_id = ?",
                    (command.nonce, command.run_id),
                ).fetchone()
                if token is None or token["used_at"] is not None:
                    raise ReplayError("review nonce is unknown or already used")
                if run["status"] != AnalysisStatus.AWAITING_HUMAN_REVIEW.value:
                    raise LedgerError(f"run is not awaiting review: {run['status']}")
                for label, expected, actual in (
                    ("artifact", run["artifact_digest"], command.artifact_digest),
                    ("analysis", run["analysis_digest"], command.analysis_digest),
                    ("token artifact", token["artifact_digest"], command.artifact_digest),
                    ("token analysis", token["analysis_digest"], command.analysis_digest),
                ):
                    if expected != actual:
                        raise StaleReviewError(f"{label} digest mismatch")
                connection.execute(
                    "UPDATE review_tokens SET used_at = ? WHERE nonce = ?",
                    (now.isoformat(), command.nonce),
                )
                connection.execute(
                    "UPDATE runs SET status = ? WHERE run_id = ?",
                    (next_status.value, command.run_id),
                )
                self._append_event(
                    connection,
                    run_id=command.run_id,
                    event_type=f"ANALYSIS_{command.action.value}",
                    actor_id=command.actor_id,
                    payload={
                        "comment": command.comment,
                        "artifact_digest": command.artifact_digest,
                        "analysis_digest": command.analysis_digest,
                    },
                    created_at=now,
                )
                connection.execute("COMMIT")
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise
        return next_status

    def save_decision(self, record: DecisionRecord) -> str:
        payload = record.model_dump(mode="json")
        digest = payload_digest(payload)
        with self._connect() as connection:
            try:
                connection.execute("BEGIN IMMEDIATE")
                run = connection.execute(
                    "SELECT status, artifact_digest, analysis_digest FROM runs WHERE run_id = ?",
                    (record.run_id,),
                ).fetchone()
                if run is None:
                    raise LedgerError(f"run not found: {record.run_id}")
                if run["status"] != AnalysisStatus.CONFIRMED.value:
                    raise LedgerError("analysis must be confirmed before recording a decision")
                if run["artifact_digest"] != record.artifact_digest:
                    raise StaleReviewError("decision artifact digest mismatch")
                if run["analysis_digest"] != record.analysis_digest:
                    raise StaleReviewError("decision analysis digest mismatch")
                connection.execute(
                    """
                    INSERT INTO decisions(run_id, decision_json, decision_digest, recorded_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        record.run_id,
                        canonical_json(payload),
                        digest,
                        record.recorded_at.isoformat(),
                    ),
                )
                self._append_event(
                    connection,
                    run_id=record.run_id,
                    event_type="DECISION_RECORDED",
                    actor_id=record.decision_owner_id,
                    payload={"decision_id": record.decision_id, "decision_digest": digest},
                    created_at=record.recorded_at,
                )
                connection.execute("COMMIT")
            except sqlite3.IntegrityError as exc:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise LedgerError("a decision already exists for this run") from exc
            except Exception:
                if connection.in_transaction:
                    connection.execute("ROLLBACK")
                raise
        return digest

    def load_decision(self, run_id: str) -> tuple[DecisionRecord, str] | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT decision_json, decision_digest FROM decisions WHERE run_id = ?", (run_id,)
            ).fetchone()
        if row is None:
            return None
        record = DecisionRecord.model_validate_json(row["decision_json"])
        digest = payload_digest(record.model_dump(mode="json"))
        if digest != row["decision_digest"]:
            raise LedgerError("stored decision digest mismatch")
        return record, digest

    def verify_event_chain(self) -> int:
        previous = "0" * 64
        count = 0
        with self._connect() as connection:
            rows = connection.execute("SELECT * FROM events ORDER BY sequence").fetchall()
        for row in rows:
            if row["previous_hash"] != previous:
                raise LedgerError("event previous-hash mismatch")
            material = {
                "run_id": row["run_id"],
                "event_type": row["event_type"],
                "actor_id": row["actor_id"],
                "payload": json.loads(row["payload_json"]),
                "previous_hash": row["previous_hash"],
                "created_at": row["created_at"],
            }
            actual = payload_digest(material)
            if actual != row["event_hash"]:
                raise LedgerError("event hash mismatch")
            previous = actual
            count += 1
        return count
