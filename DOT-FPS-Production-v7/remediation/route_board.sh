#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Exact figures are taken from the two saved scene projections.
read -r before after < <(python -B -c "import json; r=json.load(open('records/routes.json')); print(*[round(r[k]['bays']['service']['lanes'][0]['width'],1) for k in ('window','candidate')])")
magick -size 1784x1544 xc:'#101719' -gravity NorthWest \
  -font DejaVu-Sans-Mono-Bold -pointsize 21 -fill '#ffbd64' -annotate +44+32 'DOT    /    FREIGHT A                                         03.5    /    SERVICE BAY  04' \
  -font DejaVu-Sans-Bold -pointsize 51 -fill '#f4f2e9' -annotate +41+73 'How much room is left past the crates?' \
  -font DejaVu-Sans -pointsize 26 -fill '#c6d1d3' -annotate +44+151 'The door stays 1,200 mm wide. Moving and narrowing the loads opens a straight lane along the left wall.' \
  -fill '#354649' -draw 'rectangle 44,212 1740,213' \
  -font DejaVu-Sans-Mono-Bold -pointsize 22 -fill '#bccacf' -annotate +44+242 'BEFORE   /   WINDOW BUILD' -fill '#ffbd64' -annotate +900+242 'AFTER   /   YARD REPAIR' \
  -font DejaVu-Sans-Bold -pointsize 39 -fill '#f4f2e9' -annotate +42+278 "$before mm" -fill '#9ae2d1' -annotate +898+278 "$after mm" \
  -font DejaVu-Sans -pointsize 23 -fill '#b5c6c9' -annotate +300+294 'widest straight lane' -annotate +1156+294 'widest straight lane' \
  \( plates/in04-before.png -resize 840x525 \) -geometry +44+351 -composite \
  \( plates/in04-after.png -resize 840x525 \) -geometry +900+351 -composite \
  \( plates/out04-before.png -resize 840x525 \) -geometry +44+894 -composite \
  \( plates/out04-after.png -resize 840x525 \) -geometry +900+894 -composite \
  -fill '#101719e6' -draw 'rectangle 60,367 359,410 rectangle 60,910 359,953' \
  -font DejaVu-Sans-Mono-Bold -pointsize 20 -fill '#f4f2e9' -annotate +75+376 'INBOUND  /  1.58 m eye' -annotate +75+919 'OUTBOUND /  1.16 m eye' \
  -font DejaVu-Sans -pointsize 23 -fill '#c6d1d3' -annotate +44+1441 'Measured from 1.5 m outside to 5.5 m inside, using visible object bounds from 20 to 1,800 mm above the floor datum.' \
  -fill '#ffbd64' -annotate +44+1480 'Static Blender comparison   /   Player collision and movement still need an engine test.' \
  -depth 8 -strip Freight-A-Clearance.png
