#!/usr/bin/env python3
"""Fail when a pack pins anything other than the newest HeapHammer build for its Minecraft version.

For every packs/<mc>/ directory this compares mods/heaphammer.pw.toml against the
GitHub releases of DurdeuVlad/heaphammer (the same jars the release workflow uploads
to CurseForge) and checks that:

  1. the pinned filename is heaphammer-<mc>-fabric-<version>.jar for the newest
     release that ships a Fabric jar for that Minecraft version;
  2. the pinned sha1 equals the sha1 of that release asset (with --verify-hash);
  3. the CurseForge project-id is HeapHammer's and a file-id is present.

Standard library only. Set GITHUB_TOKEN to avoid the anonymous API rate limit.
Exit code 0 = all pins current, 1 = at least one stale or broken pin.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tomllib
import urllib.request
from pathlib import Path

REPO = "DurdeuVlad/heaphammer"
CURSEFORGE_PROJECT_ID = 1687734
ASSET_RE = re.compile(r"^heaphammer-(?P<mc>[0-9.]+)-fabric-(?P<ver>[0-9][0-9A-Za-z.+-]*)\.jar$")


def github(url: str, accept: str = "application/vnd.github+json") -> bytes:
    req = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": "diagnostics-pack-pin-check"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def newest_fabric_assets() -> dict[str, dict]:
    """Map Minecraft version -> {version, name, url, tag} for the newest release that ships it."""
    releases = []
    for page in range(1, 6):
        batch = json.loads(github(f"https://api.github.com/repos/{REPO}/releases?per_page=100&page={page}"))
        releases += batch
        if len(batch) < 100:
            break
    releases = [r for r in releases if not r["draft"] and not r["prerelease"]]
    releases.sort(key=lambda r: r["published_at"], reverse=True)
    newest: dict[str, dict] = {}
    for rel in releases:
        for asset in rel["assets"]:
            m = ASSET_RE.match(asset["name"])
            if m and m["mc"] not in newest:
                newest[m["mc"]] = {"version": m["ver"], "name": asset["name"], "url": asset["url"], "tag": rel["tag_name"]}
    return newest


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--packs-dir", default=Path(__file__).resolve().parent.parent / "packs", type=Path)
    ap.add_argument("--verify-hash", action="store_true", help="download each newest jar and compare its sha1 with the pin")
    args = ap.parse_args()

    newest = newest_fabric_assets()
    failures = 0
    for pack_toml in sorted(args.packs_dir.glob("*/pack.toml")):
        pack_dir = pack_toml.parent
        mc = tomllib.loads(pack_toml.read_text(encoding="utf-8-sig"))["versions"]["minecraft"]
        pin_path = pack_dir / "mods" / "heaphammer.pw.toml"
        rel = pin_path.relative_to(args.packs_dir.parent)
        problems: list[str] = []
        if not pin_path.exists():
            problems.append("HeapHammer is missing from this pack")
        else:
            pin = tomllib.loads(pin_path.read_text(encoding="utf-8-sig"))
            want = newest.get(mc)
            cf = pin.get("update", {}).get("curseforge", {})
            if want is None:
                problems.append(f"no HeapHammer GitHub release ships a Fabric jar for MC {mc}")
            elif pin["filename"] != want["name"]:
                problems.append(f"pins {pin['filename']}, newest is {want['name']} ({want['tag']})")
            elif args.verify_hash:
                digest = hashlib.sha1(github(want["url"], "application/octet-stream")).hexdigest()
                if pin["download"].get("hash-format") != "sha1" or pin["download"].get("hash") != digest:
                    problems.append(f"sha1 {pin['download'].get('hash')} does not match {want['name']} ({digest})")
            if cf.get("project-id") != CURSEFORGE_PROJECT_ID:
                problems.append(f"curseforge project-id is {cf.get('project-id')}, expected {CURSEFORGE_PROJECT_ID}")
            if not cf.get("file-id"):
                problems.append("curseforge file-id is missing")
        if problems:
            failures += 1
            for p in problems:
                print(f"::error file={rel}::MC {mc}: {p}")
        else:
            print(f"ok   MC {mc}: {pin['filename']}")
    if failures:
        print(f"{failures} pack(s) have a stale or broken HeapHammer pin. Run scripts/update-heaphammer.sh.", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
