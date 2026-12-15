"""Monta base_final.mp4 do Bake Shed cronometrado pela narração da Cilla (voz/voz_cortada.wav).
Câmera lenta com interpolação de movimento (minterpolate) para não engasgar.
Jornada: gancho (foto) -> placas -> chegada -> espaço de Natal -> foto -> bolos -> pagar -> Natal -> final."""
import json, os, subprocess
from concurrent.futures import ThreadPoolExecutor

FPS = 30
B = "../../brutos/bake-shed-stevenage/"
TONEMAP = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=200,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
GRADE = "eq=saturation=1.08:contrast=1.03"
MI = "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"

# Cortes casados com a voz (tempos da narração já sem pausas)
#   (rótulo, tipo, arquivo, início no clipe, duração no clipe, início no vídeo, fim no vídeo)
SHOTS = [
    ("gancho-foto",  "foto",  B + "26487.jpg",            0,    0,     0.000,  5.067),
    ("placa-carro",  "video", "limpo/27021_limpo.mp4",    1.60, 0.60,  5.067,  6.567),  # TikTok da Flora's Bakes
    ("placas",       "video", "limpo/27007_limpo.mp4",    0.0,  2.833, 6.567,  9.700),
    ("chegada",      "video", B + "26479.mp4",            0.0,  8.70,  9.700, 24.150),
    ("natal",        "video", B + "26480.mp4",            0.0,  5.00, 24.150, 32.050),
    ("foto-poltrona","foto2", B + "26487.jpg",            0,    0,    32.050, 40.050),
    ("porta-shed",   "video", "limpo/27021_limpo.mp4",    0.03, 0.94, 40.050, 42.000),  # "Then the cakes"
    ("carrot-cake",  "video", B + "26490.mp4",            2.8,  2.30, 42.000, 44.300),
    ("blondie",      "video", B + "26489.mp4",            0.0,  8.60, 44.300, 54.000),
    ("take-a-bag",   "video", "limpo/27021_limpo.mp4",    1.03, 0.50, 54.000, 55.100),  # "grab a bag"
    ("blondie-2",    "video", B + "26489.mp4",            8.9,  1.40, 55.100, 56.500),
    ("natal-2",      "video", B + "26480.mp4",            5.0,  3.10, 56.500, 61.600),
    ("final",        "still", B + "26489.mp4",            9.0,  0,    61.600, 73.000),
]

def is_hlg(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", p], capture_output=True, text=True)
    return "arib-std-b67" in r.stdout

def frames(a, b):
    return round(b * FPS) - round(a * FPS)

def build(i, shot):
    label, kind, src, ss, raw, t0, t1 = shot
    n = frames(t0, t1)
    out = f"seg_final/{i:02d}.mp4"
    enc = ["-c:v", "libx264", "-crf", "16", "-r", str(FPS), "-pix_fmt", "yuv420p"]
    if kind in ("foto", "foto2"):
        # gancho: aproxima devagar; segunda vez: afasta devagar a partir do rosto
        z = f"1+0.08*on/{n}" if kind == "foto" else f"1.14-0.14*on/{n}"
        y = "ih/2-(ih/zoom/2)" if kind == "foto" else "(ih/2-(ih/zoom/2))*0.75"
        vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='{y}':d={n}:s=1080x1920:fps={FPS},{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n)] + enc + [out]
    elif kind == "still":
        # quadro final do "Thank you", com um zoom bem lento por baixo do cartão
        tm = TONEMAP if is_hlg(src) else ""
        png = f"seg_final/{i:02d}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-vf",
                        f"{tm}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{GRADE}",
                        "-frames:v", "1", png], check=True)
        vf = (f"scale=2160:3840,zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
              f"d={n}:s=1080x1920:fps={FPS},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-vf", vf, "-frames:v", str(n)] + enc + [out]
    else:
        stretch = (n / FPS) / raw
        tm = TONEMAP if is_hlg(src) else ""
        slow = f"setpts={stretch:.4f}*PTS," + (MI if stretch > 1.05 else "")
        vf = (f"{tm}fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"{slow}fps={FPS},tpad=stop_mode=clone:stop_duration=1,{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", f"{raw + 0.04:.3f}", "-i", src, "-an",
               "-vf", vf, "-frames:v", str(n)] + enc + [out]
    subprocess.run(cmd, check=True)
    print("ok", label, n, "quadros", flush=True)
    return out

os.makedirs("seg_final", exist_ok=True)
# os mais lentos (interpolação) primeiro
ordem = sorted(range(len(SHOTS)), key=lambda i: -(SHOTS[i][6] - SHOTS[i][5]) * (SHOTS[i][1] == "video"))
with ThreadPoolExecutor(4) as ex:
    list(ex.map(lambda i: build(i, SHOTS[i]), ordem))

open("seg_final/lista.txt", "w").write("\n".join(f"file '{i:02d}.mp4'" for i in range(len(SHOTS))))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg_final/lista.txt",
                "-c:v", "libx264", "-crf", "16", "-g", "30", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-movflags", "+faststart", "base_final.mp4"], check=True)
json.dump({"total": SHOTS[-1][6], "cuts": [{"shot": s[0], "start": s[5], "end": s[6]} for s in SHOTS]},
          open("cortes_final.json", "w"), indent=1)
print("pronto base_final.mp4")
