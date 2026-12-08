#!/bin/bash
# usage: make_short.sh input.mp4 overlay.png output.mp4  (overlay 1080x1920 PNG: title top + «Уроки с Луней» bottom)
ffmpeg -v error -y -i "$1" -i "$2" -filter_complex "[0:v]split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:2,eq=brightness=-0.08[bg];[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2[v];[v][1:v]overlay=0:0" -c:v libx264 -crf 20 -preset medium -c:a copy -movflags +faststart "$3"
