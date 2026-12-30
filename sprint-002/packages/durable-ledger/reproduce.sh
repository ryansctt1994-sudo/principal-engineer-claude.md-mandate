#!/bin/sh
# Every claim in the README, in about 2 minutes.
set -eu
cd "$(dirname "$0")"; py=${PYTHON:-python3}; export PYTHONDONTWRITEBYTECODE=1
fixed=../chronicle-corrective-release/chronicle; [ -d "$fixed" ] || fixed=   # one row of the benchmark needs it
"$py" -m unittest; "$py" mutate.py; "$py" killtest.py sqlite "${SECONDS_EACH:-20}"; "$py" open_race.py; "$py" bench.py $fixed
sim=${CRASHSIM:-../power-loss-simulator/crashsim.py}
if [ -f "$sim" ]; then "$py" "$sim" crash_targets.py --seeds 40; else echo "simulator not found at $sim; set CRASHSIM to run the simulation"; fi
