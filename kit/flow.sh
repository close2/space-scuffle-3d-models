#!/bin/sh
# Usage: flow.sh <slug> <sheets|paint> [name1,name2]   Runs the unit's Flow image jobs; results in <slug>/flow/<job>.png.
# Only one Flow job can run on this machine: this waits for the kit's lock and for the media watcher.
d=$(readlink -f "$(dirname "$(readlink -f "$0")")/../$1")
[ -n "$3" ] && export ONLY=$3
export FLOW_PROJECT_URL=https://flow.google.com/project/f39e1ced-813f-44e1-a4bb-d3896bd8ce5c
exec flock /home/cl/scratch/blender/kit/.flow.lock sh -c '
  while p=$(cat /home/cl/scratch/media-watch/lock 2>/dev/null) && [ -n "$p" ] && kill -0 "$p" 2>/dev/null; do sleep 20; done
  curl -s localhost:9222/json/list | grep -q flow.google.com || { echo "FAIL: Chrome/Flow tab not found"; exit 1; }
  JOBS='"$d/flow/jobs_$2.json"' OUTDIR='"$d/flow"' LOG='"$d/flow/log_$2.md"' \
    /home/cl/scratch/video-qa/flow-driver/.venv/bin/python /home/cl/scratch/media-pipeline/flow/run.py /home/cl/scratch/media-pipeline/flow/kf_v2.py 2>&1 | grep -E "done|FAIL|ALL_DONE|suspect|credit" '
