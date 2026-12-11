#!/bin/sh
# usage: clean_audio.sh in.m4a out.m4a
# Light denoise, rumble cut, gentle compression, trims pauses longer than 0.45s down to 0.25s,
# trims leading/trailing silence, then normalises to Instagram loudness (-14 LUFS).
ffmpeg -v error -y -i "$1" -af "highpass=f=70,afftdn=nf=-28:tn=1,\
silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.15,\
silenceremove=stop_periods=-1:stop_duration=0.45:stop_threshold=-42dB:stop_silence=0.25,\
areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.3,areverse,\
acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,\
loudnorm=I=-14:TP=-1.5:LRA=9" -ar 48000 -c:a aac -b:a 192k "$2"
