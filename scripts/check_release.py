"""Fail-closed validation of the exact distribution pair built by CI (no uploads)."""

import argparse
from email.parser import BytesParser
import hashlib
import json
from pathlib import Path
import re
import tarfile
import tomllib
import zipfile


def verify(directory, expected_sha=None, release_tag=None):
    directory = Path(directory)
    manifest = json.loads((directory / "release-metadata.json").read_text())
    if manifest.get("schema") != 1 or manifest.get("name") != "driftlab":
        raise ValueError("Unexpected release manifest")
    version, commit = manifest["version"], manifest["commit"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Invalid release version or source commit")
    if expected_sha is not None and manifest.get("dirty", True):
        raise ValueError("Only artifacts built from a clean checkout may be promoted")
    if expected_sha is not None and commit != expected_sha:
        raise ValueError("Artifact source does not match the approved CI commit")
    if release_tag is not None and release_tag != "v" + version:
        raise ValueError("Release tag does not match artifact version")
    wheel_name = f"driftlab-{version}-py3-none-any.whl"
    source_name = f"driftlab-{version}.tar.gz"
    if set(manifest["artifacts"]) != {wheel_name, source_name}:
        raise ValueError("Unexpected distribution set")
    if {p.name for p in directory.iterdir()} != {
        wheel_name,
        source_name,
        "SHA256SUMS",
        "release-metadata.json",
    }:
        raise ValueError(
            "Release directory must contain only the reviewed distribution pair and metadata"
        )
    checksums = []
    for name in (wheel_name, source_name):
        value = hashlib.sha256((directory / name).read_bytes()).hexdigest()
        if manifest["artifacts"][name] != value:
            raise ValueError("Artifact checksum mismatch")
        checksums.append(f"{value}  {name}\n")
    if (directory / "SHA256SUMS").read_text() != "".join(checksums):
        raise ValueError("Checksum file does not match release manifest")
    with (
        zipfile.ZipFile(directory / wheel_name) as wheel,
        tarfile.open(directory / source_name) as source,
    ):
        members = source.getmembers()
        if len({m.name for m in members}) != len(members) or any(
            m.issym() or m.islnk() for m in members
        ):
            raise ValueError("Duplicate or linked source archive members")
        root = f"driftlab-{version}/"
        names = wheel.namelist()
        if len(names) != len(set(names)):
            raise ValueError("Duplicate wheel members")
        metadata = BytesParser().parsebytes(wheel.read(f"driftlab-{version}.dist-info/METADATA"))
        if (
            metadata["Name"] != manifest["name"]
            or metadata["Version"] != version
            or metadata["License-Expression"] != "MIT"
        ):
            raise ValueError("Distribution metadata mismatch")
        source_metadata = BytesParser().parsebytes(source.extractfile(root + "PKG-INFO").read())
        if source_metadata["Name"] != metadata["Name"] or source_metadata["Version"] != version:
            raise ValueError("Source/wheel version mismatch")
        project = tomllib.loads(source.extractfile(root + "pyproject.toml").read().decode())[
            "project"
        ]
        if project["version"] != version or project["name"] != manifest["name"]:
            raise ValueError("Source project metadata mismatch")
        for name in names:
            if name.startswith("driftlab/") and name.endswith(".py"):
                if wheel.read(name) != source.extractfile(root + "src/" + name).read():
                    raise ValueError("Source/wheel code mismatch")
        package_init = wheel.read("driftlab/__init__.py").decode()
        if not re.search(r'__version__\s*=\s*[\'"]' + re.escape(version) + r'[\'"]', package_init):
            raise ValueError("Python package version mismatch")
        html = wheel.read("driftlab/api/static/index.html").decode()
        for asset in re.findall(r'(?:src|href)="(/app/assets/[^\"]+)"', html):
            if "driftlab/api/static/" + asset.removeprefix("/app/") not in names:
                raise ValueError("Bundled dashboard asset missing")
        if not re.search(r'src="/app/assets/[^\"]+\.js"', html):
            raise ValueError("Bundled dashboard JavaScript missing")
        for name in [m.name for m in members] + names:
            parts = Path(name).parts
            if (
                ".." in parts
                or name.startswith("/")
                or any(p in ("node_modules", "venv", ".venv", ".env") for p in parts)
                or name.endswith((".db", ".db-wal", ".db-shm"))
            ):
                raise ValueError("Unsafe or private content in distribution")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", default="dist/release")
    parser.add_argument("--expected-sha")
    parser.add_argument("--release-tag")
    args = parser.parse_args()
    result = verify(args.directory, args.expected_sha, args.release_tag)
    print(
        f"PASS: {result['name']} {result['version']}, matching source/wheel/UI, checksums and source commit"
    )
