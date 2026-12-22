#!/bin/bash
set -eu
cd "$(dirname "$0")"
blender -b Freight-Repaired-A.blend -t 6 --python-exit-code 1 -P measured.py
python -B paths.py --export
python -B groundcheck.py
python -B bridge.py --export
