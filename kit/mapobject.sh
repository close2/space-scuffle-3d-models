#!/bin/sh
# Usage: mapobject.sh <slug> [variant...] [nopic]   Builds map_objects/<slug>/<slug>.py (see BRIEF_MAPOBJECT.md).
# The important lines go to stdout, the full log to map_objects/<slug>/log.txt.
k=$(dirname "$(readlink -f "$0")"); d=$k/../map_objects/$1; s=$1; shift
blender -b --factory-startup -P "$d/$s.py" -- "$@" > "$d/log.txt" 2>&1
grep -E "^MAP|Error|Traceback|^  File" "$d/log.txt" | tail -40
