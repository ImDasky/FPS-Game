#!/usr/bin/env bash
# Lay out original Cycles plates on a diagnostic board. Run in this directory.
set -eu
font="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
bold="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
args=(-size 2192x866 xc:'#121618' -fill '#eeaf77' -font "$bold" -pointsize 19 -annotate +32+41 'DOT     /     03.2      MATERIAL RESPONSE' -font "$font" -fill '#adb9bb' -pointsize 19 -annotate +1662+41 'Same geometry, camera and lighting per row')
titles=('01   Stock' '02   Service wear' '03   Absorbed moisture' '04   Surface film')
for i in {1..4};do
 x=$((32+536*(i-1)))
 args+=(-fill '#f9f7ec' -font "$bold" -pointsize 26 -annotate +$x+96 "${titles[$((i-1))]}")
 for f in brick metal;do
   y=118; if test "$f" = metal;then y=492;fi
   args+=('(' "plates/$f-L$i.png" -resize '520x' ')' -geometry +$x+$y -composite)
 done
done
magick "${args[@]}" -font "$bold" -pointsize 21 -fill '#eab47b' -annotate +32+460 'FIRED CLAY' -annotate +32+834 'COATED STEEL' -font "$font" -fill '#d5dedc' -pointsize 21 -annotate +252+460 'Watch the mortar darken before the water film catches the strip light.' -annotate +252+834 'Look for exposed steel around the fasteners. The intact paint stays sealed as the oxide and dust absorb moisture.' -depth 8 "$1"
