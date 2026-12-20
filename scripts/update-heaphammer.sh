#!/usr/bin/env bash
# Move every pack's HeapHammer pin to the newest CurseForge file for that pack's
# Minecraft version and loader, then refresh the index and verify the result.
# `packwiz update` talks to the CurseForge API with packwiz's built-in key, so this
# needs network access to api.curseforge.com (GitHub-hosted runners have it).
set -euo pipefail
cd "$(dirname "$0")/.."
PACKWIZ="${PACKWIZ:-packwiz}"
for dir in packs/*/; do
  dir="${dir%/}"
  echo "== $dir"
  (cd "$dir" && "$PACKWIZ" update heaphammer --yes)
done
PACKWIZ="$PACKWIZ" scripts/refresh-packs.sh
python3 scripts/check_heaphammer_pins.py --verify-hash
