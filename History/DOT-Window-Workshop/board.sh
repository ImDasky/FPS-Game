#!/bin/bash
set -e
cd "$(dirname "$0")"
magick -size 2024x1576 xc:'#101619' -gravity NorthWest \
-font DejaVu-Sans-Mono-Bold -pointsize 20 -fill '#F2BB70' -annotate +46+30 'D O T    /    F R E I G H T   A                                     03.5   /   WINDOW STUDY' \
-font DejaVu-Sans-Bold -pointsize 50 -fill '#F7F3EF' -annotate +43+62 'Dispatch window' \
-font DejaVu-Sans -pointsize 24 -fill '#B5C3C5' -annotate +46+142 'Previous detail pass' -fill '#FFBE63' -annotate +1018+142 'Rebuilt frame' \
\( plates/corner-before.png -resize 960x600 \) -geometry +46+190 -composite \
\( plates/corner-after.png -resize 960x600 \) -geometry +1018+190 -composite \
-fill '#CFDAD8' -pointsize 23 -annotate +46+804 '01    /    Lower corner      ·      Stepped jamb, corner strap, slotted fasteners, drainage hood and cast sill' \
\( plates/office-before.png -resize 960x600 \) -geometry +46+862 -composite \
\( plates/office-after.png -resize 960x600 \) -geometry +1018+862 -composite \
-annotate +46+1479 '02    /    Installed frame      ·      Returned head, divided lights, shaped glazing compound and individual wear patterns' \
-fill '#8BA2A5' -font DejaVu-Sans-Mono -pointsize 17 -annotate +46+1530 'BLENDER CYCLES     /     MATCHED CAMERAS     /     LAYOUT A     /     ART REVIEW OPEN' -depth 8 -strip Window-Frame-Study.png
