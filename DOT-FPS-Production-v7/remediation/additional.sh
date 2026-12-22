#!/bin/bash
set -eu
cd "$(dirname "$0")"
blender -b "$1" -t 8 --python-exit-code 1 -P shots.py -- service.claybefore.960.12
blender -b Freight-Repaired-A.blend -t 8 --python-exit-code 1 -P shots.py -- service.clayafter.960.12 corner.after.1440.32 office.after.1440.32
