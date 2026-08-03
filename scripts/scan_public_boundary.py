from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GIT = shutil.which("git")
if GIT is None:
    raise RuntimeError("git executable is required for the public-boundary scan")

TEXT_SUFFIXES = {
    ".cfg",
    ".ini",
    ".json",
    ".md",
    ".py",
    ".toml",
    ".txt",
    ".yaml",
    ".yml",
}
FORBIDDEN_PATTERNS = {
    "private filesystem path": re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+/"),
    "credential-shaped OpenAI key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "GitHub token": re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}
ALLOWED_PRIVATE_PATH_MARKERS = {"docs/05-evaluation/public-boundary.md"}


def _tracked_paths() -> list[Path]:
    output = subprocess.check_output(  # nosec B603
        [GIT, "ls-files", "-z"], cwd=ROOT, text=False
    )
    return [ROOT / item.decode("utf-8") for item in output.split(b"\0") if item]


def _history_texts() -> Iterable[tuple[str, str]]:
    revisions = subprocess.check_output(  # nosec B603
        [GIT, "rev-list", "--all"], cwd=ROOT, text=True
    ).splitlines()
    for revision in revisions:
        names = subprocess.check_output(  # nosec B603
            [GIT, "ls-tree", "-r", "--name-only", revision],
            cwd=ROOT,
            text=True,
        ).splitlines()
        for name in names:
            if Path(name).suffix not in TEXT_SUFFIXES:
                continue
            completed = subprocess.run(  # nosec B603
                [GIT, "show", f"{revision}:{name}"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            if completed.returncode == 0:
                yield f"{revision[:12]}:{name}", completed.stdout


def _current_texts() -> Iterable[tuple[str, str]]:
    for path in _tracked_paths():
        relative = path.relative_to(ROOT).as_posix()
        if path.suffix not in TEXT_SUFFIXES or relative in ALLOWED_PRIVATE_PATH_MARKERS:
            continue
        yield relative, path.read_text(encoding="utf-8")


def scan(*, history: bool) -> int:
    findings: list[str] = []
    source = _history_texts() if history else _current_texts()
    for location, text in source:
        for label, pattern in FORBIDDEN_PATTERNS.items():
            if pattern.search(text):
                findings.append(f"{location}: {label}")
    if findings:
        raise ValueError("public-boundary scan failed:\n" + "\n".join(sorted(findings)))
    mode = "history" if history else "current tree"
    print(f"public-boundary scan passed for {mode}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--history", action="store_true")
    args = parser.parse_args()
    return scan(history=args.history)


if __name__ == "__main__":
    raise SystemExit(main())
