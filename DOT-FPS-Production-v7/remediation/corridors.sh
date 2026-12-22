#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p plates
for phase in before after; do
    src="$1"
    if [ "$phase" = after ]; then src=Freight-Repaired-A.blend; fi
    blender -b "$src" -t 8 --python-exit-code 1 -P shots.py -- in04.$phase.1040.28 out04.$phase.1040.28 out03.$phase.1040.28
done
