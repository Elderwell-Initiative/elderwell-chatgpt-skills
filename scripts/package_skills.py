#!/usr/bin/env python3
"""Build independently installable Elderwell skill archives."""
from __future__ import annotations

import hashlib
import json
import pathlib
import stat
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "dist"
MANIFEST = ROOT / "docs" / "source-manifest.json"
SKILLS = [
    "elderwell-agora",
    "elderwell-counselling-skills-studio",
    "elderwell-differential-diagnosis-studio",
    "elderwell-government-performance-review",
    "elderwell-mysteries-and-dilemmas",
    "elderwell-news-currents",
    "elderwell-philosophical-mentor",
]
LICENSE_FILES = [
    "LICENSE.md",
    "LICENSES/CC-BY-SA-4.0.txt",
    "LICENSES/MIT.txt",
]
STAMP = (2026, 1, 1, 0, 0, 0)


def fail(message: str) -> None:
    sys.exit(f"Packaging validation failed: {message}")


def checked_file(path: pathlib.Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        fail(f"missing, non-file or symlink: {path.relative_to(ROOT)}")
    return path.read_bytes()


def put(zf: zipfile.ZipFile, name: str, content: bytes) -> None:
    info = zipfile.ZipInfo(name, STAMP)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = (stat.S_IFREG | 0o644) << 16
    zf.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def main() -> None:
    manifest = json.loads(checked_file(MANIFEST))
    listed = {}
    for record in manifest["files"]:
        path = record["path"]
        if not isinstance(path, str) or path in listed:
            fail(f"duplicate/invalid path: {path!r}")
        listed[path] = record["sha256"].lower()

    expected_slugs = set(SKILLS)
    actual_slugs = {
        p.name for p in (ROOT / "skills").iterdir() if p.is_dir()
    }
    if actual_slugs != expected_slugs:
        fail(f"skill folder mismatch: expected {sorted(expected_slugs)}, found {sorted(actual_slugs)}")

    actual_paths = {
        p.relative_to(ROOT).as_posix()
        for slug in SKILLS
        for p in (ROOT / "skills" / slug).rglob("*")
        if p.is_file() or p.is_symlink()
    }
    if actual_paths != set(listed):
        fail(f"manifest mismatch; unlisted: {sorted(actual_paths-set(listed))}; missing: {sorted(set(listed)-actual_paths)}")

    source = {}
    for rel, digest in sorted(listed.items()):
        content = checked_file(ROOT / rel)
        if hashlib.sha256(content).hexdigest() != digest:
            fail(f"SHA-256 mismatch: {rel}. Refresh and review source-manifest.json first")
        source[rel] = content

    licenses = {rel: checked_file(ROOT / rel) for rel in LICENSE_FILES}
    OUT.mkdir(exist_ok=True)
    for old in OUT.iterdir():
        if old.is_file() and (old.suffix == ".zip" or old.name == "SHA256SUMS.txt"):
            old.unlink()

    checksums = []
    for slug in SKILLS:
        filename = f"{slug}.zip"
        destination = OUT / filename
        with zipfile.ZipFile(destination, "w") as zf:
            for rel, content in source.items():
                if rel.startswith(f"skills/{slug}/"):
                    put(zf, rel[len("skills/"):], content)
            for rel, content in licenses.items():
                put(zf, f"{slug}/{rel}", content)
        with zipfile.ZipFile(destination) as zf:
            names = set(zf.namelist())
            expected = {rel[len("skills/"):] for rel in source if rel.startswith(f"skills/{slug}/")}
            expected |= {f"{slug}/{rel}" for rel in licenses}
            if names != expected or len(zf.namelist()) != len(expected):
                fail(f"archive content mismatch: {filename}")
            if f"{slug}/SKILL.md" not in names:
                fail(f"missing SKILL.md: {filename}")
            for name in names:
                if zf.read(name) != (licenses[name[len(slug)+1:]] if name[len(slug)+1:] in licenses else source[f"skills/{name}"]):
                    fail(f"archive readback mismatch: {name}")
        checksums.append(f"{hashlib.sha256(destination.read_bytes()).hexdigest()}  {filename}")
        print(f"Verified {filename} ({destination.stat().st_size:,} bytes)")

    (OUT / "SHA256SUMS.txt").write_text("\n".join(sorted(checksums)) + "\n", encoding="utf-8")
    print(f"Built {len(SKILLS)} validated standalone ZIPs and SHA256SUMS.txt")


if __name__ == "__main__":
    main()
