#!/bin/bash
# Música do vídeo de referência (uso pessoal, a pedido): começa na 1ª batida (0,093 s),
# toca até 12,887 s, volta para 4,087 s (16 batidas = 4 compassos) e vai até o fim (13,444 s).
REF=../../referencias/25866.mp4
ffmpeg -v error -y -i $REF -vn -filter_complex "\
[0:a]asplit=2[a][b];\
[a]atrim=0.093:12.902,asetpts=PTS-STARTPTS[s1];\
[b]atrim=4.072:13.444,asetpts=PTS-STARTPTS[s2];\
[s1][s2]acrossfade=d=0.03:c1=tri:c2=tri,afade=t=out:st=21.2:d=0.93,loudnorm=I=-14:TP=-1:LRA=11" -ar 48000 mix.wav
