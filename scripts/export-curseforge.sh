#!/usr/bin/env bash
# Build the CurseForge modpack zip for every pack into dist/.
# Output: dist/heaphammer-diagnostics-pack-<mc>-<version>.zip (manifest only;
# CurseForge resolves every mod by project/file ID, nothing is bundled).
set -euo pipefail
cd "$(dirname "$0")/.."
PACKWIZ="${PACKWIZ:-packwiz}"
mkdir -p dist
for dir in packs/*/; do
  dir="${dir%/}"
  read -r MC VER < <(python3 -c 'import sys,tomllib; d=tomllib.load(open(sys.argv[1],"rb")); print(d["versions"]["minecraft"], d["version"])' "$dir/pack.toml")
  out="$PWD/dist/heaphammer-diagnostics-pack-$MC-$VER.zip"
  (cd "$dir" && "$PACKWIZ" curseforge export -o "$out" >/dev/null)
  # The export refreshes the index, which strips the license line again.
  PACKWIZ="$PACKWIZ" scripts/refresh-packs.sh "$dir" >/dev/null
  python3 - "$out" <<'PY'
import json, sys, zipfile
z = zipfile.ZipFile(sys.argv[1])
names = z.namelist()
m = json.loads(z.read("manifest.json"))
assert m["name"], "pack name is empty"
assert all(f["projectID"] and f["fileID"] for f in m["files"]), "a mod has no CurseForge IDs"
bundled = [n for n in names if n.endswith(".jar")]
assert not bundled, f"jars bundled as overrides: {bundled}"
print(f'{sys.argv[1]}: {m["name"]} {m["version"]}, MC {m["minecraft"]["version"]}, {len(m["files"])} CurseForge mods')
PY
done
