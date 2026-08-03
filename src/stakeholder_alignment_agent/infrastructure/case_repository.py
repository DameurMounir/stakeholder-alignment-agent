from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from stakeholder_alignment_agent.domain.models import (
    CasePack,
    EvidenceCitation,
    Stakeholder,
    Statement,
    Topic,
)


class CaseIntegrityError(ValueError):
    """Raised when frozen case evidence cannot be trusted."""


class CaseRepository:
    def __init__(self, repo_root: Path) -> None:
        self._root = repo_root.resolve()
        self._case = (self._root / "case").resolve()
        if not self._case.is_dir():
            raise CaseIntegrityError("case directory not found")

    @staticmethod
    def _load_json(path: Path) -> Any:
        return json.loads(path.read_text(encoding="utf-8"))

    @staticmethod
    def _sha256(path: Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def _safe_case_path(self, relative: str, *, allow_expected: bool = False) -> Path:
        relative_path = Path(relative)
        if relative_path.is_absolute():
            raise CaseIntegrityError(f"absolute case path is forbidden: {relative}")
        requested = self._root / relative_path
        current = self._root
        for part in relative_path.parts:
            current = current / part
            if current.is_symlink():
                raise CaseIntegrityError(f"symlink evidence is forbidden: {relative}")
        candidate = requested.resolve()
        if self._case not in candidate.parents:
            raise CaseIntegrityError(f"path escapes case boundary: {relative}")
        expected = self._case / "expected"
        if not allow_expected and (candidate == expected or expected in candidate.parents):
            raise CaseIntegrityError("runtime access to evaluator-only material is forbidden")
        return candidate

    def verify_manifest(self) -> dict[str, Any]:
        manifest_path = self._safe_case_path("case/manifest.json")
        manifest = self._load_json(manifest_path)
        for entry in manifest["files"]:
            path = self._safe_case_path(entry["path"])
            if not path.is_file():
                raise CaseIntegrityError(f"manifest file missing: {entry['path']}")
            if self._sha256(path) != entry["sha256"]:
                raise CaseIntegrityError(f"manifest digest mismatch: {entry['path']}")
        canonical = json.dumps(
            manifest["files"], sort_keys=True, separators=(",", ":")
        ).encode("utf-8")
        digest = hashlib.sha256(canonical).hexdigest()
        if digest != manifest["artifact_digest"]:
            raise CaseIntegrityError("artifact digest mismatch")
        return manifest

    def load(self) -> CasePack:
        manifest = self.verify_manifest()
        stakeholder_payload = self._load_json(self._safe_case_path("case/stakeholders.json"))
        topic_payload = self._load_json(self._safe_case_path("case/topics.json"))
        statement_payload = self._load_json(self._safe_case_path("case/statements.json"))
        pack = CasePack(
            case_id=statement_payload["case_id"],
            artifact_digest=manifest["artifact_digest"],
            stakeholders=tuple(
                Stakeholder.model_validate(item)
                for item in stakeholder_payload["stakeholders"]
            ),
            topics=tuple(Topic.model_validate(item) for item in topic_payload["topics"]),
            statements=tuple(
                Statement.model_validate(item)
                for item in statement_payload["statements"]
            ),
        )
        for statement in pack.statements:
            source = self._safe_case_path(statement.source_path)
            text = source.read_text(encoding="utf-8")
            if text.count(statement.exact_quote) != 1:
                raise CaseIntegrityError(f"quote mismatch: {statement.id}")
            if f"## {statement.id}" not in text:
                raise CaseIntegrityError(f"statement anchor missing: {statement.id}")
        return pack

    def citation_for(self, statement: Statement) -> EvidenceCitation:
        source = self._safe_case_path(statement.source_path)
        text = source.read_text(encoding="utf-8")
        if text.count(statement.exact_quote) != 1:
            raise CaseIntegrityError(f"quote mismatch: {statement.id}")
        return EvidenceCitation(
            statement_id=statement.id,
            source_path=statement.source_path,
            exact_quote=statement.exact_quote,
            source_sha256=self._sha256(source),
        )
