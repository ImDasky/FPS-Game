#!/bin/bash
set -eu
p="$(dirname "$0")/lab/plates"
magick -size 1940x2070 xc:'#0f191c' \
 -font DejaVu-Sans-Mono-Bold -fill '#ffb67c' -pointsize 23 -annotate +52+57 'DOT   /   03.5      MODULAR ARCHITECTURE' -annotate +1527+57 'FIELD STUDY    •    07' \
 -font DejaVu-Sans-Bold -pointsize 53 -fill '#f9f4ec' -annotate +49+134 'Freight yard    /    Two layouts from one kit' \
 -font DejaVu-Sans -pointsize 25 -fill '#bbceca' -annotate +52+181 'A     Dispatch, freight and service bays across a 12 m frontage. The main passage stays 2.0 m wide and 2.4 m high.' \
 "$p/A-yard-lit.png" -geometry +50+211 -composite \
 -font DejaVu-Sans-Mono-Bold -pointsize 22 -fill '#ffb67c' -annotate +51+1416 'B    /    REORDERED BAYS' -annotate +975+1416 '01    /    TURN' -annotate +1444+1416 '02    /    CLAY' \
 \( "$p/B-yard-lit.png" -resize 895x \) -geometry +50+1440 -composite \
 \( "$p/A-turn-lit.png" -resize x560 -gravity Center -crop 445x560+0+0 +repage \) -gravity NorthWest -geometry +975+1440 -composite \
 \( "$p/A-turn-clay.png" -resize x560 -gravity Center -crop 445x560+0+0 +repage \) -gravity NorthWest -geometry +1445+1440 -composite \
 -font DejaVu-Sans -pointsize 20 -fill '#c1d3d0' -annotate +52+2045 'The service opening grows from 1.2 to 1.4 m and moves to the left.' -annotate +975+2045 'Matching views isolate physical relief from the painted finish.' -depth 8 Kit-Study-035.png
