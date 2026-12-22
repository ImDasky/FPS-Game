#!/bin/bash
# Lay out the original render plates for a static review.
set -eu
src="$(dirname "$0")/lab/plates"
font=DejaVu-Sans
magick -size 1920x1704 xc:'#101819' \
  -fill '#f9ae75' -font DejaVu-Sans-Mono-Bold -pointsize 23 -annotate +60+54 'DOT    /    03.3     ENVIRONMENTAL HISTORY                                      DEPOT 07     •     SYNTHETIC STUDY' \
  -font DejaVu-Sans-Bold -fill '#eef2ee' -pointsize 52 -annotate +58+129 'One leak across four wall sections' \
  -font "$font" -pointsize 24 -fill '#b3c8c2' -annotate +61+176 'Fresh runoff crosses a five-brick repair. Old deposits stop at its edge.' \
  "$src/rain-wide.png" -geometry +60+210 -composite \
  -font DejaVu-Sans-Mono-Bold -pointsize 21 -fill '#f9ae75' \
  -annotate +60+1235 '01    NO LEAK' -annotate +668+1235 '02    DRY RESIDUE' -annotate +1276+1235 '03    FRESH RAIN' \
  \( "$src/bypass-near.png" -resize 584x \) -geometry +60+1260 -composite \
  \( "$src/dry-near.png" -resize 584x \) -geometry +668+1260 -composite \
  \( "$src/rain-near.png" -resize 584x \) -geometry +1276+1260 -composite \
  -font "$font" -pointsize 21 -fill '#c6d4cd' \
  -annotate +60+1617 'Fixed replacement geometry and lighting' -annotate +668+1617 'The repair interrupts the earlier stain' -annotate +1276+1617 'New moisture reaches the replacement' \
  -pointsize 17 -fill '#95aba8' -annotate +60+1670 '3.0 × 1.4 m    /    217 installed positions    /    2 mm mesh pitch    /    Cycles renders    /    Offline study only' -depth 8 "$1"
