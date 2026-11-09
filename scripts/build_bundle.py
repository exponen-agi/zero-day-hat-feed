#!/usr/bin/env python3
"""Build a feed bundle (tar.gz) and manifest.json from overlays/, rules/ and watchlist/.

Standard library only. Output is deterministic: sorted paths, fixed tar metadata, gzip
mtime 0. The same inputs and --generated-at give the same bundle bytes. The manifest is
written next to the bundle, not inside it, because it records the bundle's own hash.

Usage:
  build_bundle.py --feed-version 0.1.0 [--root .] [--out dist] [--dirs overlays rules watchlist]
                  [--min-engine-version 0.0.0] [--generated-at 2026-11-07T00:00:00Z]
                  [--source NAME=URL ...]
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import re
import sys
import tarfile
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_DIRS = ["overlays", "rules", "watchlist"]
SUFFIXES = {".yml", ".yaml", ".json"}
TIERS = ("hot", "warm", "cold")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def overlay_tier(data: bytes) -> str:
    m = re.search(rb"(?m)^tier:\s*[\"']?(hot|warm|cold)[\"']?\s*(?:#.*)?$", data)
    if not m:
        raise ValueError("overlay has no valid top-level tier (hot, warm or cold)")
    return m.group(1).decode()


def collect_files(root: Path, dirs: list[str]) -> list[Path]:
    found: set[Path] = set()
    for d in dirs:
        base = root / d
        if not base.is_dir():
            continue
        for f in base.rglob("*"):
            if f.is_file() and f.suffix in SUFFIXES:
                found.add(f.relative_to(root))
    return sorted(found, key=lambda p: p.as_posix())


def build_tar_gz(root: Path, rel_paths: list[Path]) -> bytes:
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.PAX_FORMAT) as tar:
        for rel in rel_paths:
            data = (root / rel).read_bytes()
            info = tarfile.TarInfo(rel.as_posix())
            info.size = len(data)
            info.mtime = 0
            info.mode = 0o644
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            tar.addfile(info, io.BytesIO(data))
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0, compresslevel=9) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def build(root: Path, out_dir: Path, feed_version: str, min_engine_version: str,
          generated_at: str, sources: list[dict], dirs: list[str]) -> tuple[Path, Path]:
    rel_paths = collect_files(root, dirs)
    files = []
    tiers = dict.fromkeys(TIERS, 0)
    for rel in rel_paths:
        data = (root / rel).read_bytes()
        tier = None
        if rel.parts[0] == "overlays":
            try:
                tier = overlay_tier(data)
            except ValueError as e:
                raise ValueError(f"{rel.as_posix()}: {e}") from None
            tiers[tier] += 1
        files.append({"path": rel.as_posix(), "sha256": sha256_bytes(data),
                      "bytes": len(data), "tier": tier})
    bundle = build_tar_gz(root, rel_paths)
    manifest = {
        "schema_version": 1,
        "feed_version": feed_version,
        "generated_at": generated_at,
        "min_engine_version": min_engine_version,
        "tiers": tiers,
        "files": files,
        "sources": sources,
        "bundle_sha256": sha256_bytes(bundle),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    bundle_path = out_dir / f"zero-day-hat-feed-{feed_version}.tar.gz"
    manifest_path = out_dir / "manifest.json"
    bundle_path.write_bytes(bundle)
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return bundle_path, manifest_path


def parse_sources(items: list[str], retrieved_at: str) -> list[dict]:
    sources = []
    for item in items:
        name, sep, url = item.partition("=")
        if not sep or not name or not url:
            raise ValueError(f"--source must be NAME=URL, got {item!r}")
        sources.append({"name": name, "url": url, "retrieved_at": retrieved_at})
    return sources


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--feed-version", required=True)
    ap.add_argument("--root", default=".", type=Path)
    ap.add_argument("--out", default="dist", type=Path)
    ap.add_argument("--dirs", nargs="+", default=DEFAULT_DIRS)
    ap.add_argument("--min-engine-version", default="0.0.0")
    ap.add_argument("--generated-at",
                    default=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    ap.add_argument("--source", action="append", default=[], metavar="NAME=URL")
    args = ap.parse_args(argv)
    try:
        sources = parse_sources(args.source, args.generated_at)
        bundle, manifest = build(args.root, args.out, args.feed_version,
                                 args.min_engine_version, args.generated_at,
                                 sources, args.dirs)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    print(f"wrote {bundle}\nwrote {manifest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
