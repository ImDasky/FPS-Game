#!/bin/bash
set -e
cd "$(dirname "$0")"
for n in yard-color stock-color aggregate; do
 magick data/$n.png -sampling-factor 4:4:4 -quality 96 data/$n.jpg
done
