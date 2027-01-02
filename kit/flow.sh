#!/bin/sh
# Usage: flow.sh <slug> <sheets|paint|video> [name1,name2]   Runs the unit's Flow jobs; results in <slug>/flow/<job>.png (video: .mp4).
# Only one Flow job runs at a time on this machine; the runner queues for the lock.
# video: <slug>/flow/jobs_video.json = {name: {"start": png, "prompt": str}}, the picture becomes the first frame (Flow /animate,
# 720p; costs credits, the runner prints the page's credit line and refuses more than FLOW_MAX_CREDITS, default 12). FLOW_DRY=1
# sets the job up and prints the cost without generating. Only when the task text asks for a Flow video.
d=$(readlink -f "$(dirname "$(readlink -f "$0")")/../$1")
[ -n "$3" ] && export ONLY=$3
export FLOW_PROJECT_URL=https://flow.google.com/project/f39e1ced-813f-44e1-a4bb-d3896bd8ce5c
snippet=/home/cl/scratch/media-pipeline/flow/kf_own_tab.py
[ "$2" = video ] && snippet=${FLOW_VIDEO_SNIPPET:-$(dirname "$(readlink -f "$0")")/flow_video.py}
# The runner opens its own Flow tab, takes kit/.flow.lock and waits for the media watcher itself: never wrap it in flock.
JOBS="$d/flow/jobs_$2.json" OUTDIR="$d/flow" LOG="$d/flow/log_$2.md" \
  /home/cl/scratch/audio-venv/bin/python -u /home/cl/scratch/media-pipeline/audio/tools/flow_run.py "$snippet" 2>&1 \
  | grep -E "done|FAIL|ALL_DONE|suspect|credit|^note"
