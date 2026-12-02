#!/usr/bin/env bash
# Assemble Rocket Star Dash video.mp4 (27 s, 1920x1080, 30 fps, H.264).
#   0-3 s   scene 1: the prompt, typed out (PIL)
#   3-9 s   scene 2: the agent at work in a terminal (PIL)
#   9-21 s  scene 3: real gameplay, 360 deterministic frames shot in
#           headless Chromium from game/index.html (?frame=N)
#   21-24 s scene 4: final score + "Come build on make.fun" (PIL)
#   24-27 s official make.fun 16:9 referral end card (press pack, used
#           as it is, sha256 acda1171…b58e) with referral code a19xwx6w
#           typed into its field after the field rests (1.433 s).
# The make.fun brand badge overlays the first 24 s, as the press kit asks.
# The badge file is a 1920x1080 transparent sheet whose visible pill
# sits at (96,96)-(426,224); it is cropped to the pill in the filter
# graph (the file itself is untouched) and placed bottom-right, so it
# never covers the game's score panel at the top left.
set -euo pipefail
cd "$(dirname "$0")/.."

CODE="a19xwx6w"
FONT=/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf
ADV=37.328125
CARD=build/makefun-card-16x9.mp4
BADGE=build/makefun-badge-16x9.png

# --- 1. main 24 s clip from the four frame sequences -------------------
ffmpeg -v error -y \
  -framerate 30 -i build/frames/s1_%04d.png \
  -framerate 30 -i build/frames/s2_%04d.png \
  -framerate 30 -start_number 540 -i build/gameframes/g%04d.png \
  -framerate 30 -i build/frames/s4_%04d.png \
  -i "$BADGE" \
  -filter_complex \
    "[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0,format=yuv420p[main]; \
     [4:v]crop=330:128:96:96[badge]; \
     [main][badge]overlay=1550:912:enable='lt(t,24)'[v]" \
  -map "[v]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p \
  -r 30 -video_track_timescale 30 build/main.mp4

# --- 2. end card: type the referral code in after the field rests -----
# caret cover (manifest: x430 y692 9x81, white) + one drawtext per char,
# chars appearing left to right from t=1.5 s, 0.09 s apart.
DT=""
for i in 0 1 2 3 4 5 6 7; do
  CH="${CODE:$i:1}"
  X=$(python3 -c "print(432 + $i * $ADV)")
  T=$(python3 -c "print(1.5 + $i * 0.09)")
  DT="${DT},drawtext=fontfile=$FONT:text='$CH':fontsize=62:fontcolor=0x191419:x=$X:y=733-(ascent-descent)/2:enable='gte(t,$T)'"
done
ffmpeg -v error -y -i "$CARD" \
  -vf "fps=30,drawbox=x=430:y=692:w=9:h=81:color=white:t=fill:enable='gte(t,1.433)'${DT},format=yuv420p" \
  -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 \
  -video_track_timescale 30 build/card_coded.mp4

# --- 3. main + card ------------------------------------------------------
ffmpeg -v error -y -i build/main.mp4 -i build/card_coded.mp4 \
  -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0[v]" \
  -map "[v]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p \
  -r 30 -video_track_timescale 30 -movflags +faststart video.mp4

ffprobe -v error -show_entries format=duration,size \
  -show_entries stream=width,height,avg_frame_rate,codec_name \
  -of default=nw=1 video.mp4
ls -la video.mp4
