#!/bin/bash
set -e
cd "$(dirname "$0")"
blender -b "$1" -t 8 --python-exit-code 1 -P build.py -- save corner.after.1440.34 office.after.1440.42 cross.after.1440.30 ribbon.after.1440.28 corner.clay.1120.12
