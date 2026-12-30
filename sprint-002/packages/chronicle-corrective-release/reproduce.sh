#!/bin/sh
# Usage: ./reproduce.sh [LOCAL_CATHEDRAL_VERIFIED_CLONE]   Works in a temporary directory; reads the clone only.
set -eu
here=$(cd "$(dirname "$0")" && pwd); rev=6bfebd4c7054647854d1fac49a39183495e1ae59; py=${PYTHON:-python3}; secs=${SECONDS_EACH:-20}
src=${1:-https://github.com/ryansctt1994-sudo/cathedral-verified}; [ -d "$src" ] && src=$(cd "$src" && pwd)
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; export PYTHONDONTWRITEBYTECODE=1
git clone -q --no-checkout "$src" "$t/a"; git -C "$t/a" checkout -q --detach "$rev"; cp -r "$t/a" "$t/b"; git -C "$t/b" apply "$here/chronicle-durability.patch"
for f in chronicle.py test_chronicle.py VERIFICATION_REPORT.md test_results.log; do cmp "$t/b/chronicle/$f" "$here/chronicle/$f"; done; echo "upstream $rev + patch = the files in chronicle/"
for v in a b; do [ $v = a ] && n="as published" || n="corrected   "
  echo "$n  tests:  $("$py" "$t/$v/chronicle/test_chronicle.py" | grep PASSED | tr -s ' ')"
  echo "$n  probes: $("$py" "$here/probes.py" "$t/$v/chronicle" | tail -1)"
  echo "$n  race:   $("$py" "$here/race_c04.py" "$t/$v/chronicle" "$secs")" || true
done
echo "corrected     kills:  $("$py" "$here/killtest.py" "$t/b/chronicle" "$secs")"
"$py" "$here/mutate.py"
sim=${CRASHSIM:-$here/../power-loss-simulator/crashsim.py}
if [ -f "$sim" ]; then CHRONICLE_ORIGINAL="$t/a/chronicle" "$py" "$sim" "$here/crash_targets.py" --seeds 40
else echo "simulator not found at $sim; set CRASHSIM to run the simulation"; fi
