#!/usr/bin/env bash
# Install one pack exactly the way a server admin would (packwiz-installer pulling
# every mod from CurseForge and checking its hash), boot a dedicated Fabric server,
# and fail unless it reaches "Done" with the pinned HeapHammer version loaded and
# HeapHammer completes a chunk run and an entity run with a report for each.
# Usage: scripts/boot-smoke.sh packs/<mc> <workdir>
# Needs: the Java to test on PATH, packwiz, curl, python3.
set -euo pipefail
PACK_DIR="$(cd "$1" && pwd)"
WORK="$(mkdir -p "$2" && cd "$2" && pwd)"
PACKWIZ="${PACKWIZ:-packwiz}"
TIMEOUT="${BOOT_TIMEOUT:-600}"

read -r MC LOADER < <(python3 -c 'import sys,tomllib; v=tomllib.load(open(sys.argv[1],"rb"))["versions"]; print(v["minecraft"], v["fabric"])' "$PACK_DIR/pack.toml")
HH_VERSION="$(python3 -c 'import re,sys,tomllib; f=tomllib.load(open(sys.argv[1],"rb"))["filename"]; print(re.search(r"-fabric-(.+)\.jar$", f).group(1))' "$PACK_DIR/mods/heaphammer.pw.toml")"
echo "MC $MC, Fabric Loader $LOADER, expecting HeapHammer $HH_VERSION"

cd "$WORK"
INSTALLER="$(curl -fsSL https://meta.fabricmc.net/v2/versions/installer | python3 -c 'import json,sys; print(next(i["version"] for i in json.load(sys.stdin) if i["stable"]))')"
curl -fsSL -o fabric-server-launch.jar "https://meta.fabricmc.net/v2/versions/loader/$MC/$LOADER/$INSTALLER/server/jar"
curl -fsSL -o packwiz-installer-bootstrap.jar https://github.com/packwiz/packwiz-installer-bootstrap/releases/latest/download/packwiz-installer-bootstrap.jar
# Fetch packwiz-installer ourselves: the bootstrap's own update check calls the
# anonymous GitHub API, which rate-limits shared CI runners (HTTP 403).
curl -fsSL -o packwiz-installer.jar https://github.com/packwiz/packwiz-installer/releases/latest/download/packwiz-installer.jar

# Serve the pack over HTTP, as a host would, and install it server-side.
(cd "$PACK_DIR" && exec "$PACKWIZ" serve --port 8080) > packwiz-serve.log 2>&1 &
SERVE_PID=$!
trap 'kill $SERVE_PID 2>/dev/null || true' EXIT
for _ in $(seq 30); do curl -fs -o /dev/null http://localhost:8080/pack.toml && break; sleep 1; done
java -jar packwiz-installer-bootstrap.jar --bootstrap-no-update --bootstrap-main-jar packwiz-installer.jar -g -s server http://localhost:8080/pack.toml
ls -1 mods

echo "eula=true" > eula.txt
printf 'online-mode=false\nlevel-type=flat\nspawn-protection=0\n' > server.properties

mkfifo console
exec 3<>console
java -Xms1G -Xmx2G -jar fabric-server-launch.jar nogui <&3 > server.log 2>&1 &
SERVER_PID=$!
status=1
for _ in $(seq "$TIMEOUT"); do
  if grep -q 'Done (' server.log; then status=0; break; fi
  if ! kill -0 $SERVER_PID 2>/dev/null; then break; fi
  sleep 1
done

# A pack that boots can still have a broken workload, so run two and need their reports.
runs=0
run_and_wait() {
  echo "$1" >&3
  for _ in $(seq 300); do
    kill -0 $SERVER_PID 2>/dev/null || return 1
    if [ "$(grep -c 'Report saved successfully' server.log)" -gt "$runs" ]; then runs=$((runs + 1)); return 0; fi
    sleep 1
  done
  return 1
}
if [ $status -eq 0 ]; then
  run_and_wait "hh run chunks" && run_and_wait "hh run entities" || true
  sleep 3
fi
if [ $status -eq 0 ] && kill -0 $SERVER_PID 2>/dev/null; then echo stop >&3; wait $SERVER_PID || true; else kill $SERVER_PID 2>/dev/null || true; fi
cat server.log

[ $status -eq 0 ] || { echo "::error::MC $MC server did not reach Done"; exit 1; }
grep -Eq "^\s*- heaphammer $HH_VERSION\b" server.log || grep -Eq "heaphammer $HH_VERSION" server.log \
  || { echo "::error::MC $MC booted but HeapHammer $HH_VERSION is not in the loaded mod list"; exit 1; }
[ $runs -eq 2 ] || { echo "::error::MC $MC booted but only $runs of 2 HeapHammer runs gave a report"; exit 1; }
grep -Ei 'PASS|SUSPICIOUS|INCONCLUSIVE|FAIL' server.log | grep -i 'hh\|heaphammer\|verdict' | cut -c1-300 || true
echo "PASS: MC $MC reached Done with HeapHammer $HH_VERSION loaded and completed 2 runs"
grep -m1 'Done (' server.log
