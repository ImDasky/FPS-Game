#!/bin/bash
set -e
cd "$(dirname "$0")"
args=(-size 1880x2054 xc:'#10181B' -gravity NorthWest -font DejaVu-Sans-Mono-Bold -fill '#F1B049' -pointsize 20 -annotate +48+32 'D O T     /     F R E I G H T   A                                    03.5     +     CLOSE RANGE REVIEW' -font DejaVu-Sans-Bold -fill '#F2F0E9' -pointsize 54 -annotate +44+69 'Beyond the brickwork' -font DejaVu-Sans -fill '#96ABAE' -pointsize 24 -annotate +48+153 'Original kit    /    v6' -fill '#F1B049' -annotate +952+153 'Revised study    /    same camera')
y=200
for plate in switch meter office;do
 case $plate in
 switch) desc="01    /    Isolator         Folded hood, hinged cover, rotary grip, index and cable glands";;
 meter) desc="02    /    Meter cabinet         Recessed gauge, service lock and louvered cover";;
 office) desc="03    /    Dispatch         Glazing stops, blinds, reflected yard and occupied room depth";;
 esac
 args+=( \( plates/$plate-before.png -resize 880x550 \) -geometry +48+$y -composite \( plates/$plate-after.png -resize 880x550 \) -geometry +952+$y -composite -font DejaVu-Sans -pointsize 24 -fill '#CAD3D2' -annotate +48+$((y+565)) "$desc")
 y=$((y+612))
done
magick "${args[@]}" -strip -depth 8 Depot-Detail-Study.png
