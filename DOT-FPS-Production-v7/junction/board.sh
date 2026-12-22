#!/bin/bash
set -eu
p="$(dirname "$0")/lab/plates"
magick -size 1800x1810 xc:'#101917' \
 -font DejaVu-Sans-Mono-Bold -fill '#fbb479' -pointsize 22 -annotate +60+54 'DOT    /    03.4     PHYSICAL ASSEMBLY                                      GATE 03     •     DEPOT STUDY' \
 -font DejaVu-Sans-Bold -pointsize 50 -fill '#f5f3ec' -annotate +58+126 'Building around a fixed opening' \
 -font DejaVu-Sans -pointsize 23 -fill '#b9c8c4' -annotate +60+174 'A 2,000 × 2,400 mm passage with a steel lining, projecting sill and continuous masonry return' \
 "$p/gate-lit.png" -geometry +60+205 -composite \
 -font DejaVu-Sans-Mono-Bold -fill '#fbb479' -pointsize 20 -annotate +60+1316 '01   FRAME AND FIXING' -annotate +628+1316 '02   FOOT AND SILL' -annotate +1196+1316 '03   RETURN IN CLAY' \
 \( "$p/jamb-lit.png" -resize 544x \) -geometry +60+1342 -composite \
 \( "$p/toe-lit.png" -resize 544x \) -geometry +628+1342 -composite \
 \( "$p/corner-clay.png" -resize 544x \) -geometry +1196+1342 -composite \
 -font DejaVu-Sans -pointsize 19 -fill '#dfede8' -annotate +60+1726 'Washer seated on the painted face' -annotate +628+1726 'Plinth closes the grade change' -annotate +1196+1726 'Shared edge through all 34 courses' \
 -pointsize 17 -fill '#94aaa6' -annotate +60+1772 'Original Blender study    /    Local geometry checks    /    Gameplay and cooked performance remain unverified' -depth 8 Junction-Study-034.png
