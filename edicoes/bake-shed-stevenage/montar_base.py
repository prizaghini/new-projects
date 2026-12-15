"""Monta base.mp4 do vídeo do Bake Shed (1080x1920, 30 fps, sem áudio).
Ordem segue a jornada: chegada -> placas -> garagem -> cantinho de Natal -> foto -> bolos."""
import json, os, subprocess

FPS = 30
B = "../../brutos/bake-shed-stevenage/"
TONEMAP = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=200,format=gbrpf32le,"
           "zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,")
GRADE = "eq=saturation=1.08:contrast=1.03"

# (arquivo, início no clipe, duração, rótulo)
SHOTS = [
    ("limpo/27007_limpo.mp4",      0.0, 3.8,   "placas"),
    (B + "26479.mp4",              0.0, 10.75, "chegada"),
    (B + "26480.mp4",              0.0, 9.4,   "garagem-natal"),
    (B + "26487.jpg",              0,   3.5,   "foto-poltrona"),
    (B + "26490.mp4",              0.0, 7.75,  "carrot-cake"),
    (B + "26489.mp4",              0.0, 14.3,  "blondie"),       # últimos 4 s congelados
]
# câmera lenta (fator de alongamento) para dar tempo à locução
SLOW = {"placas": 1/0.75, "chegada": 1/0.8, "garagem-natal": 1/0.85, "carrot-cake": 1/0.85}
HOLD = {"blondie": 4.0}   # segura o último quadro (s)

def is_hlg(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", p], capture_output=True, text=True)
    return "arib-std-b67" in r.stdout

os.makedirs("seg", exist_ok=True)
lista, t, cortes = [], 0.0, []
for i, (src, ss, dur, label) in enumerate(SHOTS):
    n = round(dur * FPS)
    out = f"seg/{i:02d}.mp4"
    if src.endswith(".jpg"):
        vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
              f"zoompan=z='1+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},"
              f"{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n), out]
    else:
        tm = TONEMAP if is_hlg(src) else ""
        sp = f"setpts={SLOW[label]:.4f}*PTS," if label in SLOW else ""
        sp += f"tpad=stop_mode=clone:stop_duration={HOLD[label]}," if label in HOLD else ""
        vf = f"{tm}{sp}fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{GRADE},format=yuv420p"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-an", "-vf", vf, "-frames:v", str(n), out]
    subprocess.run(cmd + ["-c:v", "libx264", "-crf", "16", "-r", str(FPS)], check=True)
    lista.append(f"file '{out}'")
    cortes.append({"shot": label, "start": round(t, 3), "dur": round(n / FPS, 3)})
    t += n / FPS

open("seg/lista.txt", "w").write("\n".join(l.replace("seg/", "") for l in lista))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg/lista.txt",
                "-c:v", "libx264", "-crf", "16", "-g", "30", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-movflags", "+faststart", "base.mp4"], check=True)
json.dump({"total": round(t, 3), "cuts": cortes}, open("cortes.json", "w"), indent=1)
for c in cortes: print(c)
print("total", round(t, 3))
