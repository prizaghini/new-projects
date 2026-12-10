"""Monta o corte base (sem texto, sem áudio) no ritmo da música.
Uso: python3 montar_base.py  -> gera base.mp4 e cortes.json"""
import json, subprocess, os
B = "../../brutos/natal-2026-12-04/"
FPS = 30
MUSIC_START = 0.0
# Música da referência (107,7 BPM), com 1ª batida alinhada a 0 s e um salto de 16 batidas
# (12,887 s -> 4,087 s) para chegar a ~22 s. Ver musica_referencia.sh.
_b = [0.093,0.673,1.254,1.834,2.438,2.995,3.529,4.087,4.621,5.178,5.712,6.269,6.803,7.361,7.895,
      8.429,8.986,9.543,10.101,10.658,11.215,11.773,12.33,12.887]
SPLICE = 12.887 - 0.093
END = SPLICE + (13.444 - 4.087)
BEATS = [x - 0.093 for x in _b[:23]] + [SPLICE + (x - 4.087) for x in _b[7:]]
while BEATS[-1] + 0.557 < END - 0.05: BEATS.append(BEATS[-1] + 0.557)
BEATS.append(END)   # o último plano vai até o fim da música
# (arquivo, início no clipe em s, nº de batidas, rótulo)
SHOTS = [
    ("25871.mp4",             0.056, 4, "entrada", {"freeze_at": 1.161, "freeze_for": 0.567}),
    ("24904.mp4",             2.6, 2, "letreiro-welcome"),
    ("24904.mp4",             6.2, 2, "letreiro-wonderland"),
    ("24920.mp4",             2.0, 2, "arvore-de-natal"),
    ("24939.mp4",             3.5, 2, "christmas-market"),
    ("20261204_172542.mp4",   0.0, 2, "circus-bar"),
    ("20261204_172628.mp4",   2.0, 1, "teto-circo"),
    ("20261204_172557.mp4",   0.4, 1, "mestre-picadeiro"),
    ("25870.mp4",             0.2, 2, "jogo-bolas"),
    ("24930.mp4",             2.0, 2, "comida"),
    ("20261204_180507.mp4",   6.5, 2, "quebra-nozes"),
    ("20261204_183008.mp4",  12.0, 1, "plateia"),
    ("20261204_183339.mp4",   9.0, 2, "palco-roxo"),
    ("20261204_200008.mp4",   4.0, 2, "sax-luz"),
    ("20261204_200138.mp4",   6.5, 2, "bracos-pra-cima"),
    ("24935.mp4",             2.2, 2, "brinde"),
    ("20261204_200258.jpg",   0,   2, "careta"),
    ("25062.png",             0,   2, "drone"),
    ("./fotos_tratadas/20261204_193344_grade.jpg", 0, None, "nos-dois"),   # None = até o fim
]
# Clipes gravados em HDR (HLG) são convertidos para SDR BT.709 (compatível com qualquer celular/app)
TONEMAP = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=200,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
def is_hlg(path):
    r = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=color_transfer",
                        "-of","csv=p=0",path], capture_output=True, text=True)
    return "arib-std-b67" in r.stdout
# Variante sem a foto da careta: VARIANTE=sem-careta python3 montar_base.py
VARIANTE = os.environ.get("VARIANTE", "")
if VARIANTE == "sem-careta":
    SHOTS = [x for x in SHOTS if x[3] != "careta"]
    SHOTS = [(x[0], x[1], 3, *x[3:]) if x[3] in ("bracos-pra-cima", "brinde") else x for x in SHOTS]
os.makedirs("seg", exist_ok=True)
k = 0; t = 0.0; cuts = []; files = []
for i, (src, ss, nb, label, *extra) in enumerate(SHOTS):
    opts = extra[0] if extra else {}
    if nb is None: nb = len(BEATS) - 1 - k
    t0, t1 = BEATS[k] - MUSIC_START, BEATS[k + nb] - MUSIC_START
    f0, f1 = round(t0 * FPS), round(t1 * FPS); n = f1 - f0
    k += nb
    out = f"seg/{i:02d}_{label}.mp4"
    grade = "null" if src.startswith("./") else "eq=saturation=1.12:contrast=1.04"  # foto já tratada: sem grade extra
    if src.endswith((".jpg", ".png")):
        vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':"
              f"y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},{grade},format=yuv420p")
        cmd = ["ffmpeg","-v","error","-y","-loop","1","-i",(src if src.startswith("./") else B+src),"-vf",vf,"-frames:v",str(n),out]
    else:
        freeze = ""
        if "freeze_at" in opts:   # congela um quadro (ex.: braços abertos) por um tempo, depois segue
            freeze = (f"loop=loop={round(opts['freeze_for']*FPS)}:size=1:start={round(opts['freeze_at']*FPS)},"
                      f"setpts=N/FRAME_RATE/TB,")
        vf = f"{TONEMAP if is_hlg(B+src) else ''}fps={FPS},{freeze}scale=1080:-2,crop=1080:1920,{grade},format=yuv420p"
        cmd = ["ffmpeg","-v","error","-y","-ss",str(ss),"-i",B+src,"-an","-vf",vf,"-frames:v",str(n),out]
    cmd[-1:-1] = ["-c:v","libx264","-crf","16","-preset","fast","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709"]
    subprocess.run(cmd, check=True)
    cuts.append({"shot": label, "src": src, "start": round(f0/FPS,3), "dur": round(n/FPS,3)})
    files.append(out)
with open("seg/list.txt","w") as fh:
    fh.writelines(f"file '{os.path.basename(f)}'\n" for f in files)
BASE = "base_sem_careta.mp4" if VARIANTE == "sem-careta" else "base.mp4"
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i","seg/list.txt","-c","copy",BASE],check=True)
json.dump({"music_start":MUSIC_START,"total":round(round((BEATS[k]-MUSIC_START)*FPS)/FPS,3),"cuts":cuts},open("cortes_sem_careta.json" if VARIANTE == "sem-careta" else "cortes.json","w"),indent=1)
print(json.dumps(cuts[-1]), "total", BEATS[k]-MUSIC_START)
