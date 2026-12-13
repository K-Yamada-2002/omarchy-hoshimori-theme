#!/bin/bash
set -eu
cd "$(dirname "$0")"
clock=$(mktemp)
trap 'unlink "$clock"' EXIT
printf '%s' '%{eif:trunc(n/24):d:2}:%{eif:trunc(mod(n,24)*2.5):d:2}' > "$clock"
serif=$(fc-match -f '%{file}' 'Noto Serif CJK JP')
mono=$(fc-match -f '%{file}' 'monospace')
ffmpeg -loglevel error -y -i media/hoshimori.mp4 -vf "
drawbox=x=60:y=950:w=3:h=68:color=0xde4d3d:t=fill,
drawtext=fontfile=$serif:text='星守   Hoshimori':fontsize=36:x=82:y=947:fontcolor=0xffebe2,
drawtext=fontfile=$mono:text='OMARCHY   /   KASANE':fontsize=17:x=84:y=1004:fontcolor=0xccaba7,
drawtext=fontfile=$mono:textfile=$clock:fontsize=44:x=w-tw-64:y=946:fontcolor=0xffebe2,
drawtext=fontfile=$mono:text='TOKYO   24 DEC 2026':fontsize=17:x=w-tw-64:y=1004:fontcolor=0xccaba7" \
-c:v libx264 -threads 6 -preset fast -crf 15 -pix_fmt yuv420p -movflags +faststart media/hoshimori-24h.mp4
ffmpeg -loglevel error -y -i media/hoshimori-24h.mp4 -vf 'fps=6,scale=800:450:flags=lanczos' -c:v libwebp_anim -quality 84 -loop 0 media/day.webp
