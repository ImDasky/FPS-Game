#!/bin/bash
set -eu
cd "$(dirname "$0")"
blender -b "$1" -t 8 --python-exit-code 1 -P site.py -- save
bash measure.sh
bash views.sh Freight-Repaired-A.blend after
