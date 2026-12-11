#!/bin/sh
# usage: prep_broll.sh in.(mp4|mov) out.webm [start_sec] [length_sec]
# Crops/scales her phone footage to 1080x1920, 30fps, no sound, gentle grade, VP9 (Chromium renders it).
S=${3:-0}; L=${4:-12}
ffmpeg -v error -y -ss "$S" -t "$L" -i "$1" -an -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,eq=contrast=1.06:saturation=1.08,format=yuv420p" \
  -c:v libvpx-vp9 -b:v 0 -crf 34 -deadline realtime -cpu-used 8 -row-mt 1 "$2"
