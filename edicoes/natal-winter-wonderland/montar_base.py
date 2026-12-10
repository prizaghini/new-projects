"""Monta o corte base (sem texto, sem áudio) no ritmo da música.
Uso: python3 montar_base.py  -> gera base.mp4 e cortes.json"""
import json, subprocess, os
B = "../../brutos/natal-2026-12-04/"
FPS = 30
MUSIC_START = 10.31          # batida da faixa onde o vídeo começa
import librosa
_y, _sr = librosa.load("../../sons/festive-loop-130bpm.mp3", sr=22050)
_, _b = librosa.beat.beat_track(y=_y, sr=_sr)
BEATS = [float(x) for x in librosa.frames_to_time(_b, sr=_sr) if x >= MUSIC_START - 0.01]
# (arquivo, início no clipe em s, nº de batidas, rótulo)
SHOTS = [
    ("24917.mp4",             0.2, 4, "entrada"),
    ("24904.mp4",             2.6, 2, "letreiro-welcome"),
    ("24904.mp4",             6.2, 2, "letreiro-wonderland"),
    ("20261204_171801.mp4",   0.3, 2, "arvore-bar"),
    ("20261204_172542.mp4",   0.0, 2, "circus-bar"),
    ("20261204_172542.mp4",   8.5, 1, "fine-wines"),
    ("20261204_172628.mp4",   2.0, 1, "teto-circo"),
    ("20261204_172557.mp4",   0.4, 1, "mestre-picadeiro"),
    ("20261204_172557.mp4",   5.0, 1, "crianca"),
    ("20261204_195705.jpg",   0,   2, "lustre-pretzel"),
    ("20261204_175215.mp4",   2.2, 1, "jogo-bolas"),
    ("20261204_182017.jpg",   0,   1, "esquis"),
    ("20261204_180507.mp4",   6.5, 2, "quebra-nozes"),
    ("20261204_180507.mp4",  13.5, 1, "quebra-nozes-verde"),
    ("20261204_183008.mp4",  12.0, 1, "plateia"),
    ("20261204_183339.mp4",   9.0, 1, "palco-roxo"),
    ("20261204_183008.mp4",   5.0, 1, "plateia-luzes"),
    ("20261204_200008.mp4",   4.0, 2, "sax-luz"),
    ("20261204_200008.mp4",  18.5, 1, "sax-fumaca"),
    ("20261204_200138.mp4",   6.5, 2, "bracos-pra-cima"),
    ("20261204_200258.jpg",   0,   2, "careta"),
    ("20261204_193344.jpg",   0,   4, "nos-dois"),
]
os.makedirs("seg", exist_ok=True)
k = 0; t = 0.0; cuts = []; files = []
for i, (src, ss, nb, label) in enumerate(SHOTS):
    t0, t1 = BEATS[k] - MUSIC_START, BEATS[k + nb] - MUSIC_START
    f0, f1 = round(t0 * FPS), round(t1 * FPS); n = f1 - f0
    k += nb
    out = f"seg/{i:02d}_{label}.mp4"
    grade = "eq=saturation=1.12:contrast=1.04"
    if src.endswith(".jpg"):
        vf = (f"scale=2160:-2,crop=2160:3840,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':"
              f"y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},{grade},format=yuv420p")
        cmd = ["ffmpeg","-v","error","-y","-loop","1","-i",B+src,"-vf",vf,"-frames:v",str(n),out]
    else:
        vf = f"fps={FPS},scale=1080:-2,crop=1080:1920,{grade},format=yuv420p"
        cmd = ["ffmpeg","-v","error","-y","-ss",str(ss),"-i",B+src,"-an","-vf",vf,"-frames:v",str(n),out]
    cmd[-1:-1] = ["-c:v","libx264","-crf","16","-preset","fast"]
    subprocess.run(cmd, check=True)
    cuts.append({"shot": label, "src": src, "start": round(f0/FPS,3), "dur": round(n/FPS,3)})
    files.append(out)
with open("seg/list.txt","w") as fh:
    fh.writelines(f"file '{os.path.basename(f)}'\n" for f in files)
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i","seg/list.txt","-c","copy","base.mp4"],check=True)
json.dump({"music_start":MUSIC_START,"total":round(round((BEATS[k]-MUSIC_START)*FPS)/FPS,3),"cuts":cuts},open("cortes.json","w"),indent=1)
print(json.dumps(cuts[-1]), "total", BEATS[k]-MUSIC_START)
