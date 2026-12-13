#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p previews/courtyard/calendar
for row in "evening-newyear 01-01T16:21" "evening-rain 12-13T16:12 rain" "spring 03-10T13:00" "summer 07-10T13:00" "autumn 10-12T15:00" "winter 12-15T12:00" "rain 06-01T14:00 rain" "fog 05-01T05:20 fog" "snow 12-03T20:00 snow" "rest 12-13T02:00" "stars 07-07T20:30" "moon 09-25T19:30" "eve 12-31T19:30" "newyear 01-01T07:00" "meteor 12-13T23:12" "bow 12-14T06:55"; do
  read -r name at weather <<< "$row"
  ./sky/kasane.py preview --config sky/location.toml --scene courtyard --at "2026-${at}+09:00" --weather "${weather:-seasonal}" --output "previews/courtyard/calendar/$name.jpg"
done
cd previews/courtyard/calendar
for names in 'seasons spring summer autumn winter' 'weather rain fog snow rest' 'events newyear stars moon eve'; do
  read -r dest a b c d <<< "$names"
  magick montage "$a.jpg" "$b.jpg" "$c.jpg" "$d.jpg" -tile 2x2 -geometry 720x405+2+2 -background '#090d18' -sampling-factor 4:4:4 -quality 96 "$dest.jpg"
done

magick moon.jpg -crop 590x276+665+540 +repage -resize 885x414 moon-haiden-detail.png
cp moon.jpg moon-haiden.jpg
magick montage evening-newyear.jpg evening-rain.jpg eve.jpg moon.jpg -tile 2x2 -geometry 720x405+2+2 -background '#090d18' -sampling-factor 4:4:4 -quality 96 review.jpg
