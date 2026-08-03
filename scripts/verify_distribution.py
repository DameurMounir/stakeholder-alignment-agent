from __future__ import annotations

import tarfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
REQUIRED = {
    "stakeholder_alignment_agent/__init__.py",
    "stakeholder_alignment_agent/py.typed",
    "stakeholder_alignment_agent/presentation/cli.py",
}
FORBIDDEN_PARTS = {"case", "evaluation", "tests", ".github", ".git"}


def _wheel_members(path: Path) -> set[str]:
    with zipfile.ZipFile(path) as archive:
        return set(archive.namelist())


def _sdist_members(path: Path) -> set[str]:
    with tarfile.open(path) as archive:
        return set(archive.getnames())


def _check_members(members: set[str], *, strip_prefix: bool) -> None:
    normalized: set[str] = set()
    for member in members:
        parts = Path(member).parts
        if strip_prefix and len(parts) > 1:
            member = Path(*parts[1:]).as_posix()
            parts = Path(member).parts
        normalized.add(member)
        if FORBIDDEN_PARTS.intersection(parts):
            raise ValueError(f"forbidden distribution member: {member}")
    missing = {item for item in REQUIRED if not any(name.endswith(item) for name in normalized)}
    if missing:
        raise ValueError(f"required distribution members missing: {sorted(missing)}")


def main() -> None:
    wheels = sorted(DIST.glob("*.whl"))
    sdists = sorted(DIST.glob("*.tar.gz"))
    if len(wheels) != 1 or len(sdists) != 1:
        raise ValueError("expected exactly one wheel and one source distribution")
    _check_members(_wheel_members(wheels[0]), strip_prefix=False)
    _check_members(_sdist_members(sdists[0]), strip_prefix=True)
    print("distribution contents verified")


if __name__ == "__main__":
    main()
