#!/bin/bash
# Mixa narração + música (CC0) com ducking e normaliza em -14 LUFS.
set -e
cd "$(dirname "$0")"
DUR=73.0
ffmpeg -v error -y -i voz/voz_cortada.wav -stream_loop 1 -i ../../sons/bake-shed/happy-winter-loop.mp3 -filter_complex "
[0:a]highpass=f=80,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,apad=whole_dur=${DUR},asplit=2[voz][sc];
[1:a]aresample=48000,atrim=0:${DUR},loudnorm=I=-27:TP=-6,afade=t=in:d=0.8,afade=t=out:st=$(echo "$DUR-2.5"|bc):d=2.5[mus];
[mus][sc]sidechaincompress=threshold=0.03:ratio=4:attack=30:release=400[musd];
[voz][musd]amix=inputs=2:normalize=0:duration=first[mix]" -map "[mix]" -ac 2 -ar 48000 mix_pre.wav
read I TP LRA TH OFF < <(ffmpeg -v info -i mix_pre.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2>&1 | python3 -c "
import sys,json,re; j=json.loads(re.search(r'\{[^}]+\}',sys.stdin.read()).group()); print(j['input_i'],j['input_tp'],j['input_lra'],j['input_thresh'],j['target_offset'])")
ffmpeg -v error -y -i mix_pre.wav -af "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$I:measured_TP=$TP:measured_LRA=$LRA:measured_thresh=$TH:offset=$OFF:linear=true,aresample=48000" -ar 48000 mix_final.wav
ffmpeg -v info -i mix_final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I|Peak):" | tail -2
