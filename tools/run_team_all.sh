#!/bin/bash
# 3 tasks at a time (each run is its own dtv8 process and project folder)
cd "$(dirname "$0")/.."
W=$(mktemp -d -t pilotT-XXXX)
python3 -c "import json;print('\n'.join(json.load(open('results/tasks.json'))))" | xargs -P 3 -I{} python3 tools/run_team.py {} $W
