#!/bin/bash
# v3: só a narração (1.2x), sem música, em -14 LUFS.
set -e
cd "$(dirname "$0")"
DUR=65.267
ffmpeg -v error -y -i voz/voz_rapida.wav -af "highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,apad=whole_dur=${DUR},afade=t=out:st=$(echo "$DUR-0.8"|bc):d=0.8" -ar 48000 mix_pre.wav
read I TP LRA TH OFF < <(ffmpeg -v info -i mix_pre.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json,re; j=json.loads(re.search(r'\{[^}]+\}',sys.stdin.read()).group()); print(j['input_i'],j['input_tp'],j['input_lra'],j['input_thresh'],j['target_offset'])")
ffmpeg -v error -y -i mix_pre.wav -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,aresample=48000" -ac 2 -ar 48000 mix_final.wav
ffmpeg -v info -i mix_final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
