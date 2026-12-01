"""Build a wheel and source archive with the compiled dashboard included.

Run with the project's Python environment: python scripts/build_release.py
Requires the build backend version declared in pyproject.toml; Node/npm are needed only to build the frontend.
"""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import hashlib
import tomllib
import json
import os
import re

root = Path(__file__).resolve().parents[1]
subprocess.run(["npm", "run", "build", "--prefix", str(root / "frontend")], check=True)
release = root / "dist" / "release"
release.mkdir(parents=True, exist_ok=True)
if any(release.iterdir()):
    raise SystemExit("dist/release is not empty; archive the previous release before rebuilding")
with tempfile.TemporaryDirectory(prefix="driftlab-release-") as directory:
    staging = Path(directory)
    shutil.copytree(
        root / "src", staging / "src", ignore=shutil.ignore_patterns("__pycache__", "*.egg-info")
    )
    shutil.rmtree(staging / "src" / "driftlab" / "api" / "static", ignore_errors=True)
    shutil.copytree(
        root / "frontend" / "dist",
        staging / "src" / "driftlab" / "api" / "static",
        dirs_exist_ok=True,
    )
    for name in (
        "pyproject.toml",
        "README.md",
        "LICENSE",
        "decisions.md",
        "instructions.md",
        "SECURITY.md",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "Dockerfile",
        "compose.yaml",
        "requirements.lock",
        "uv.lock",
        ".env.example",
        ".dockerignore",
    ):
        shutil.copy2(root / name, staging / name)
    for name in ("docs", "examples", "scripts", "tests", "deploy", ".github"):
        shutil.copytree(root / name, staging / name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(
        root / "frontend",
        staging / "frontend",
        ignore=shutil.ignore_patterns("node_modules", "dist", "coverage", ".vite", ".DS_Store"),
    )
    version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
    readme = staging / "README.md"
    readme.write_text(
        re.sub(
            r"\]\((?!https?://|#)([^)]+)\)",
            lambda m: f"](https://github.com/VIVEKBSUTAR/driftlab/blob/v{version}/{m.group(1)})",
            readme.read_text(),
        )
    )
    (staging / "MANIFEST.in").write_text(
        "recursive-include src/driftlab/api/static *\nrecursive-include docs *\nrecursive-include examples *\nrecursive-include scripts *\nrecursive-include tests *\nrecursive-include frontend *\nrecursive-include deploy *\nrecursive-include .github *\ninclude decisions.md instructions.md SECURITY.md CONTRIBUTING.md CHANGELOG.md Dockerfile compose.yaml requirements.lock uv.lock .env.example .dockerignore\n"
    )
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from setuptools.build_meta import build_wheel, build_sdist; import sys; output=sys.argv[1]; build_wheel(output); build_sdist(output)",
            str(release),
        ],
        cwd=staging,
        check=True,
    )
version = tomllib.loads((root / "pyproject.toml").read_text())["project"]["version"]
artifacts = [
    release / f"driftlab-{version}-py3-none-any.whl",
    release / f"driftlab-{version}.tar.gz",
]
assert all(path.exists() for path in artifacts), "Release artifact missing"
(release / "SHA256SUMS").write_text(
    "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in artifacts)
)
commit = (
    os.getenv("GITHUB_SHA")
    or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=root, text=True).strip()
)
source_status = subprocess.check_output(
    ["git", "status", "--porcelain", "--untracked-files=all"], cwd=root, text=True
)
if source_status:
    print("Source checkout contains changes:\n" + source_status, flush=True)
(release / "release-metadata.json").write_text(
    json.dumps(
        {
            "schema": 1,
            "dirty": bool(source_status),
            "name": "driftlab",
            "version": version,
            "commit": commit,
            "artifacts": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in artifacts},
        },
        indent=2,
    )
    + "\n"
)
subprocess.run([sys.executable, str(root / "scripts" / "check_release.py")], cwd=root, check=True)
subprocess.run(
    [sys.executable, "-m", "twine", "check", "--strict", *map(str, artifacts)], check=True
)
print(f"Release artifacts: {release}")
