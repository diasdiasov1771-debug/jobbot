#!/bin/bash
# Kadrlar + George ovozi -> yakuniy MP4 (1080x1920, 25fps, -14 LUFS)
set -e
cd "$(dirname "$0")"
ffmpeg -y -v error -framerate 25 -pattern_type glob -i "${SEQ:-seq}/s*.jpg" -i ../voice/${VOICE:-toliq_George.mp3} \
  -filter_complex "[1:a]apad,loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -shortest \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart ${OUTV:-dantela_reels_v1.mp4}
ffprobe -v error -show_entries format=duration -of csv=p=0 ${OUTV:-dantela_reels_v1.mp4}
