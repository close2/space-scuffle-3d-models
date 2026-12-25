#!/bin/sh
# Usage: unit.sh <slug> [args...]   (args: see run() in unitkit.py). Log tail goes to stdout, full log to <slug>/log.txt
d=$(dirname "$(readlink -f "$0")")/../$1; shift
blender -b --factory-startup -P "$d/unit.py" -- "$@" > "$d/log.txt" 2>&1
grep -E "^(UNIT|WARN|FX|PAINT|ATLAS|Error|Traceback)|Error|^  File|overlap" "$d/log.txt" | tail -40
