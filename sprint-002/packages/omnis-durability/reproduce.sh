#!/bin/sh
# Usage: ./reproduce.sh [LOCAL_OMNIS_CLONE]   Works in a temporary directory; reads the clone only.
set -eu
here=$(cd "$(dirname "$0")" && pwd); rev=61879b9a026017372bd2e5c4c5caa50885b4c67c; py=${PYTHON:-python3}
src=${1:-https://github.com/ryansctt1994-sudo/OMNIS}; [ -d "$src" ] && src=$(cd "$src" && pwd)
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT; export PYTHONDONTWRITEBYTECODE=1
git clone -q --no-checkout "$src" "$t/a"
git -C "$t/a" cat-file -e "$rev^{commit}" 2>/dev/null || git -C "$t/a" fetch -q origin "$rev" 2>/dev/null || git -C "$t/a" fetch -q origin '+refs/*:refs/fetched/*'
git -C "$t/a" checkout -q --detach "$rev"; cp -r "$t/a" "$t/b"; git -C "$t/b" apply "$here/omnis-durability.patch"
suite() { (cd "$1" && "$py" -m unittest discover -s foundation 2>&1 | tail -3 | tr '\n' ' '); echo; }
echo "as published: $(suite "$t/a")"
echo "patched:      $(suite "$t/b")"
cp "$t/b/foundation/test_durability.py" "$t/a/foundation/"
echo "new test on the published code (4 failures expected): $(cd "$t/a/foundation" && "$py" -m unittest test_durability 2>&1 | grep -c '^FAIL:')"
sim=${CRASHSIM:-$here/../power-loss-simulator/crashsim.py}
if [ -f "$sim" ]; then OMNIS_FOUNDATION="$t/a/foundation" OMNIS_PATCHED="$t/b/foundation" "$py" "$sim" "$here/crash_targets.py" --seeds "${SEEDS:-40}"
else echo "simulator not found at $sim; set CRASHSIM to run the simulation"; fi
