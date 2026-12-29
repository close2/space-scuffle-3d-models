#!/bin/sh
# Usage: flow.sh <slug> <sheets|paint> [name1,name2]   Runs the unit's Flow image jobs; results in <slug>/flow/<job>.png.
# Only one Flow job runs at a time on this machine; the runner queues for the lock.
d=$(readlink -f "$(dirname "$(readlink -f "$0")")/../$1")
[ -n "$3" ] && export ONLY=$3
export FLOW_PROJECT_URL=https://flow.google.com/project/f39e1ced-813f-44e1-a4bb-d3896bd8ce5c
# The runner opens its own Flow tab, takes kit/.flow.lock and waits for the media watcher itself: never wrap it in flock.
JOBS="$d/flow/jobs_$2.json" OUTDIR="$d/flow" LOG="$d/flow/log_$2.md" \
  /home/cl/scratch/audio-venv/bin/python -u /home/cl/scratch/media-pipeline/audio/tools/flow_run.py /home/cl/scratch/media-pipeline/flow/kf_own_tab.py 2>&1 \
  | grep -E "done|FAIL|ALL_DONE|suspect|credit"
