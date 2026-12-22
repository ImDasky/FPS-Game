#!/bin/bash
set -eu
cd "$(dirname "$0")"
magick -size 1936x2128 xc:'#101619' -gravity NorthWest \
-font DejaVu-Sans-Mono-Bold -pointsize 20 -fill '#F4B96D' -annotate +42+28 'DOT     /     FREIGHT   A                                           03.5     /     ASSEMBLY REVIEW' \
-font DejaVu-Sans-Bold -pointsize 49 -fill '#F4F2E9' -annotate +40+60 'From the grate to the service bay' \
-font DejaVu-Sans -pointsize 25 -fill '#B6C5C8' -annotate +42+140 'Before   /   Window pass' -fill '#FFBE63' -annotate +976+140 'After   /   Yard pass' \
\( plates/apron-before.png -resize 918x574 \) -geometry +42+188 -composite \
\( plates/apron-after.png -resize 918x574 \) -geometry +976+188 -composite \
-fill '#CFDAD8' -pointsize 23 -annotate +42+774 '01    /    Forecourt      ·      Recessed drain, separate grate bars, chipped slab edges and a worn stripe that breaks at the joints' \
\( plates/service-before.png -resize 918x574 \) -geometry +42+828 -composite \
\( plates/service-after.png -resize 918x574 \) -geometry +976+828 -composite \
-annotate +42+1414 '02    /    Service entrance      ·      Mapped jambs, lips and boots on both sides, wall panels and protected lower edges' \
\( plates/post-before.png -resize 918x574 \) -geometry +42+1468 -composite \
\( plates/post-after.png -resize 918x574 \) -geometry +976+1468 -composite \
-annotate +42+2054 '03    /    Ground contact      ·      Anchored post, rolled cap, drainpipe outlet and a waterline set by the paving heights' \
-depth 8 -strip Depot-Remediation.png
