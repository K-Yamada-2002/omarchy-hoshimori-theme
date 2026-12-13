#!/bin/bash
set -eu
cd "$(dirname "$0")"

for row in "dawn 13T06:58" "day 13T11:42" "dusk 13T16:12" "night 24T21:45" "midnight 13T23:30"; do read -r name instant <<< "$row"; ./sky/kasane.py preview --scene courtyard --config sky/location.toml --at "2026-12-${instant}+09:00" --output "previews/courtyard/$name.jpg"; done
cd previews/courtyard; magick montage dawn.jpg day.jpg dusk.jpg night.jpg -resize 720x405 -background '#11191e' -tile 2x -geometry +2+2 -sampling-factor 4:4:4 -quality 93 all.jpg
magick night.jpg -crop 880x590+520+164 +repage detail.png
magick night.jpg -crop 1070x457+43+623 +repage inlays.png
magick day.jpg -crop 340x238+1344+622 +repage bench.png
magick night.jpg -crop 410x376+837+679 +repage cat.png
cd ../..
for name in 1-night 2-dawn 3-day 4-dusk; do cp "previews/courtyard/${name#*-}.jpg" "backgrounds/$name.jpg"; done
magick backgrounds/1-night.jpg -resize 1280x720 preview.png
omarchy agent look theme "$PWD" --out "$PWD/previews/courtyard/palette.png"
