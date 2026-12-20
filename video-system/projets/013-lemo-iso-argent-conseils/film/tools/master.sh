#!/bin/sh
# Master and mux with the system ffmpeg (6.x is enough here: the loudness pass runs on the WAV alone, then the
# picture is copied). Two-pass loudnorm to −14 LUFS, true peak −1.5 dB.   master.sh video.mp4 mix.wav out.mp4
set -e
V=$1; A=$2; O=$3; T=$(mktemp -d)
M=$(ffmpeg -hide_banner -nostats -i "$A" -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g() { echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -hide_banner -loglevel error -y -i "$A" -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -c:a pcm_s16le "$T/master.wav"
ffmpeg -hide_banner -loglevel error -y -i "$V" -i "$T/master.wav" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$O"
rm -rf "$T"
ffmpeg -hide_banner -nostats -i "$O" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tr -s ' ' | sed 's/^/  /'
