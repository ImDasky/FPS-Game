#!/bin/bash
set -eu
cd "$(dirname "$0")"
args=()
for spec in apron.1280.24 service.1200.24 yard.1480.26 post.1120.22 interior.1120.24 steel.1120.20 turn.1040.18 roof.1040.18 street.1040.18; do
  args+=("${spec%%.*}.$2.${spec#*.}")
done
args+=("apron.clay$2.960.10")
blender -b "$1" -t 8 --python-exit-code 1 -P shots.py -- "${args[@]}"
