#!/usr/bin/env bash
# Boot a real Forge server with every jar in <server>/mods, drive it, restart it, print the log's problems.
# A third-party mod that stops the boot can be left out by naming a jar glob in compat/exclude.txt.
# Usage: run-forge.sh <server dir> <own jars dir>
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); SRV=$(cd "$1" && pwd); OWN=$(cd "$2" && pwd)
cd "$SRV"
echo eula=true > eula.txt
echo '-Xms2G -Xmx8G -XX:+UseG1GC' > user_jvm_args.txt
printf '%s\n' online-mode=false enable-rcon=true rcon.password=test rcon.port=25575 level-seed=424242 \
  max-tick-time=-1 view-distance=8 simulation-distance=6 > server.properties
problems() {
  echo "== most repeated warnings and errors"
  grep -hE '/(ERROR|WARN|FATAL)\]' logs/latest.log | sed -E 's/^\[[^]]*\] //; s/[0-9]+/N/g' | cut -c1-220 | sort | uniq -c | sort -rn | head -40
  echo "== lines naming Vlad's mods"
  grep -hiE 'heaphammer|gatehouse|contour|dwurdy' logs/latest.log | grep -E 'ERROR|WARN|FATAL|Exception|Mixin' | cut -c1-300 | head -40
  ls crash-reports 2>/dev/null
}
boot() {
  rm -f logs/latest.log
  ./run.sh nogui < /dev/null > console.log 2>&1 &
  RUNNER=$!
  for _ in $(seq 900); do
    grep -q 'Done (' logs/latest.log 2>/dev/null && { grep -m1 'Done (' logs/latest.log; return 0; }
    kill -0 $RUNNER 2>/dev/null || break
    sleep 1
  done
  echo "BOOT FAILED"
  grep -nE 'Failure message|Missing or unsupported|Mod ID|requires|Caused by|Exception' console.log | cut -c1-300 | head -60
  tail -40 console.log | cut -c1-300
  problems
  for f in crash-reports/*; do [ -f "$f" ] && head -60 "$f"; done
  pkill -P $RUNNER 2>/dev/null
  return 1
}
boot || exit 1
JPID=$(pgrep -P $RUNNER java || echo $RUNNER)
python3 "$HERE/drive.py" "$OWN" "$SRV" "$JPID"; RESULT=$?
problems
kill $JPID; wait $RUNNER
echo "== second boot on the same world"
boot || exit 1
kill "$(pgrep -P $RUNNER java || echo $RUNNER)"; wait $RUNNER
grep -E 'ERROR|FATAL' logs/latest.log | cut -c1-200 | sort -u | head -10
exit $RESULT
