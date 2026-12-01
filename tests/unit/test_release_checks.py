"""Distribution promotion rejects substituted, stale, or mixed artifacts."""

import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tarfile
import zipfile
import pytest

spec = importlib.util.spec_from_file_location(
    "release_checks", Path(__file__).parents[2] / "scripts/check_release.py"
)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


@pytest.fixture
def release(tmp_path):
    version = "0.2.1"
    wheel = tmp_path / f"driftlab-{version}-py3-none-any.whl"
    source = tmp_path / f"driftlab-{version}.tar.gz"
    metadata = (
        f"Metadata-Version: 2.4\nName: driftlab\nVersion: {version}\nLicense-Expression: MIT\n\n"
    )
    code = f'__version__ = "{version}"\n'
    with zipfile.ZipFile(wheel, "w") as archive:
        archive.writestr(f"driftlab-{version}.dist-info/METADATA", metadata)
        archive.writestr("driftlab/__init__.py", code)
        archive.writestr(
            "driftlab/api/static/index.html", '<script src="/app/assets/main.js"></script>'
        )
        archive.writestr("driftlab/api/static/assets/main.js", 'console.log("fixture")')
    with tarfile.open(source, "w:gz") as archive:
        for name, value in {
            "PKG-INFO": metadata,
            "src/driftlab/__init__.py": code,
            "pyproject.toml": f'[project]\nname="driftlab"\nversion="{version}"\n',
        }.items():
            data = value.encode()
            info = tarfile.TarInfo(f"driftlab-{version}/" + name)
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))
    artifacts = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (wheel, source)}
    (tmp_path / "SHA256SUMS").write_text(
        "".join(f"{value}  {name}\n" for name, value in artifacts.items())
    )
    (tmp_path / "release-metadata.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "dirty": False,
                "name": "driftlab",
                "version": version,
                "commit": "a" * 40,
                "artifacts": artifacts,
            }
        )
    )
    return tmp_path


def test_release_accepts_matching_artifacts(release):
    assert checks.verify(release, "a" * 40, "v0.2.1")["version"] == "0.2.1"


@pytest.mark.parametrize("sha,tag", [("b" * 40, "v0.2.1"), ("a" * 40, "v0.2.0")])
def test_release_rejects_wrong_commit_or_tag(release, sha, tag):
    with pytest.raises(ValueError):
        checks.verify(release, sha, tag)


def test_release_rejects_substituted_bytes(release):
    path = release / "driftlab-0.2.1-py3-none-any.whl"
    path.write_bytes(path.read_bytes() + b"changed")
    with pytest.raises(ValueError, match="checksum"):
        checks.verify(release)


def test_release_rejects_stale_extra_distributions(release):
    (release / "driftlab-0.1.0.tar.gz").write_bytes(b"stale")
    with pytest.raises(ValueError, match="only"):
        checks.verify(release)


def test_release_does_not_promote_dirty_checkout(release):
    path = release / "release-metadata.json"
    data = json.loads(path.read_text())
    data["dirty"] = True
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="clean checkout"):
        checks.verify(release, "a" * 40, "v0.2.1")
