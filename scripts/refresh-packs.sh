#!/usr/bin/env bash
# Rebuild every packs/<mc>/index.toml with packwiz and put back the license line
# that `packwiz refresh` strips from pack.toml (see CONTRIBUTING.md and Decision.md D-006).
# Usage: scripts/refresh-packs.sh [packs/<mc> ...]   (default: all packs)
set -euo pipefail
cd "$(dirname "$0")/.."
PACKWIZ="${PACKWIZ:-packwiz}"
dirs=("$@"); [ ${#dirs[@]} -eq 0 ] && dirs=(packs/*/)
for dir in "${dirs[@]}"; do
  dir="${dir%/}"
  (cd "$dir" && "$PACKWIZ" refresh >/dev/null)
  if ! grep -q '^license = ' "$dir/pack.toml"; then
    sed -i 's/^pack-format = \(.*\)$/pack-format = \1\nlicense = "LGPL-3.0-only"/' "$dir/pack.toml"
  fi
  echo "refreshed $dir"
done
