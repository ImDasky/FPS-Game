#!/bin/bash
set -e
cd "$(dirname "$0")"
if [[ $# -ge 2 ]]; then
blender -b "$1" -t 3 --python-exit-code 1 -P inventory.py -- records/base.json
blender -b "$2" -t 3 --python-exit-code 1 -P inventory.py -- records/detail.json
fi
blender -b Freight-Window-A.blend -t 3 --python-exit-code 1 -P inventory.py -- records/current.json
blender -b Freight-Window-A.blend -t 3 --python-exit-code 1 -P kit/lab/reopen.py -- records/current-geometry.json
blender -b Freight-Window-A.blend -t 3 --python-exit-code 1 -P probe.py -- records/probes.json
