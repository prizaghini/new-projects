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
SHOTS = [  # v9: teaser = luzes de Natal + close da fachada do shed; frase-gancho na velocidade normal; frase-gancho nova no começo (teaser rápido) + tudo empurrado 3.375 s
    ("teaser-natal",  "video", B + "26480.mp4",            2.0,  1.800,  0.000,  1.800),
    ("teaser-shed",   "still", B + "26479.mp4",            5.8,  0,      1.800,  4.042),  # v10: quadro reto da fachada (câmera nivelada), com aproximação lenta
    ("gancho-blondie","video", B + "26489.mp4",            6.3,  4.00,      4.042,   8.272),
    ("chegada-shed",  "video", B + "26479.mp4",            5.0,  2.50,      8.272,  11.000),  # v12: "little cake shed" (curto)
    ("tiktok-porta",  "video", "limpo/27021_porta_semlegenda.mp4", 0.0, 1.967, 11.000,  12.967),  # v20: velocidade normal, sem câmera lenta  # "I saw it on TikTok"
    ("chegada-longe", "video", B + "26479.mp4",            1.0,  7.095,    12.967,  20.062),  # "before you even get there" (aparece o Natal)
    ("placas",        "placa", "limpo/27007_limpo.mp4",    0.0,  1.75,   20.062,  24.222),  # corta antes de virar p/ a rua
    ("natal",         "video", B + "26480.mp4",            0.0,  5.00,   24.222,  30.772),
    ("foto-poltrona", "foto2", B + "26487.jpg",            0,    0,      30.772,  37.442),
    ("prateleira",    "video", B + "26490.mp4",            1.4,  1.32,   37.442,  38.762),  # "Then the cakes" (prateleira de bolos)
    ("carrot-cake",   "video", B + "26490.mp4",            2.8,  2.25,   38.762,  40.992),
    ("blondie",       "video", B + "26489.mp4",            0.0,  6.30,   40.992,  49.092),
    ("take-a-bag",    "video", "limpo/27021_limpo.mp4",    1.03, 0.50,   49.092,  49.902),  # "grab a bag"
    ("carrot-sai",    "video", B + "26490.mp4",            5.1,  1.30,   49.902,  51.162),  # "off you go"
    ("natal-2",       "video", B + "26480.mp4",            1.0,  5.40,   51.162,  55.362),  # v25: espaço, a poltrona só no fim, com fusão para a foto
    ("final",         "fotofim", B + "26487.jpg",          0,    0,      55.362,  65.267),  # Cilla sentada na poltrona
]

def is_hlg(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=color_transfer", "-of", "csv=p=0", p], capture_output=True, text=True)
    return "arib-std-b67" in r.stdout

def frames(a, b):
    return round(b * FPS) - round(a * FPS)

# v4: baixa o vídeo do gancho para o texto (no topo) não cobrir o bolo;
# o espaço de cima é preenchido com a mesma imagem desfocada e escurecida
SHIFT = {"gancho-blondie": 560}
EXTRA = {"natal-2": 36}   # v25: quadros a mais que continuam em movimento por baixo da fusão para a foto final
STATIC = {"teaser-shed"}   # v12: sem movimento (o zoom fazia a imagem tremer)
# v9: close na fachada do shed (recorte central + leve aproximação)
ZOOM = {"teaser-shed": (675, 1200, 250, 380, 0.0), "chegada-shed": (930, 1653, 150, 130, 0.0)}

def aproximar(out, w, h, x, y, push):
    tmp = out.replace(".mp4", "_largo.mp4")
    os.replace(out, tmp)
    vf = (f"crop={w}:{h}:{x}:{y},scale=1296:2304:flags=lanczos,"
          f"zoompan=z='1+{push}*min(on/90\\,1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", vf,
                    "-c:v", "libx264", "-crf", "16", "-r", str(FPS), out], check=True)

def baixar(out, dy):
    tmp = out.replace(".mp4", "_alto.mp4")
    os.replace(out, tmp)
    fc = (f"[0:v]split=2[a][b];[a]scale=1296:2304,crop=1080:1920,boxblur=40:2,eq=brightness=-0.10[bg];"
          f"[b]crop=1080:{1920 - dy}:0:0,format=yuva420p,"
          f"geq=lum='p(X,Y)':cb='p(X,Y)':cr='p(X,Y)':a='if(lt(Y,140),255*Y/140,255)'[fg];"
          f"[bg][fg]overlay=0:{dy},format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-filter_complex", fc, "-map", "[v]",
                    "-c:v", "libx264", "-crf", "16", "-r", str(FPS), out], check=True)

def build(i, shot):
    label, kind, src, ss, raw, t0, t1 = shot
    n = frames(t0, t1) + EXTRA.get(label, 0)
    out = f"seg_final/{i:02d}.mp4"
    enc = ["-c:v", "libx264", "-crf", "16", "-r", str(FPS), "-pix_fmt", "yuv420p"]
    if kind in ("foto", "foto2"):
        # gancho: aproxima devagar; segunda vez: afasta devagar a partir do rosto
        z = f"1+0.08*on/{n}" if kind == "foto" else f"1.14-0.14*on/{n}"
        y = "ih/2-(ih/zoom/2)" if kind == "foto" else "(ih/2-(ih/zoom/2))*0.75"
        vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
              f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='{y}':d={n}:s=1080x1920:fps={FPS},{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-vf", vf, "-frames:v", str(n)] + enc + [out]
    elif kind == "fotofim":
        prev = f"seg_final/{i-1:02d}.mp4"
        while not os.path.exists(prev + ".ok"):
            import time; time.sleep(2)
        cauda = f"seg_final/{i-1:02d}_cauda.mp4"   # v25: o plano anterior continua andando enquanto some
        fc = (f"[0:v]scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
              f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},{GRADE},format=yuva420p[foto];"
              f"[1:v]format=yuva420p,fade=t=out:st=0.0:d=1.2:alpha=1[vazia];"
              f"[foto][vazia]overlay=0:0:shortest=0:eof_action=pass,format=yuv420p[v]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-i", cauda,
               "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n)] + enc + [out]
    elif kind == "still":
        # quadro final do "Thank you", com um zoom bem lento por baixo do cartão
        tm = TONEMAP if is_hlg(src) else ""
        png = f"seg_final/{i:02d}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-vf",
                        f"{tm}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{GRADE}",
                        "-frames:v", "1", png], check=True)
        zz = "1" if label in STATIC else f"1+0.06*on/{n}"
        vf = (f"scale=2160:3840,zoompan=z='{zz}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
              f"d={n}:s=1080x1920:fps={FPS},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", png, "-vf", vf, "-frames:v", str(n)] + enc + [out]
    elif kind == "placa":
        slow_n = round(min(3.0, n / FPS - 0.6) * FPS)
        stretch = (slow_n / FPS) / raw
        vf = (f"fps={FPS},setpts={stretch:.4f}*PTS,{MI}fps={FPS},tpad=stop_mode=clone:stop_duration={(n - slow_n) / FPS + 0.5:.3f},"
              f"scale=1296:2304,zoompan=z='1+0.12*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
              f"{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", f"{raw:.3f}", "-i", src, "-an",
               "-vf", vf, "-frames:v", str(n)] + enc + [out]
    else:
        stretch = (n / FPS) / raw
        tm = TONEMAP if is_hlg(src) else ""
        slow = f"setpts={stretch:.4f}*PTS," + (MI if stretch > 1.05 else "")
        vf = (f"{tm}fps={FPS},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
              f"{slow}fps={FPS},tpad=stop_mode=clone:stop_duration=1,{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-t", f"{raw + 0.04:.3f}", "-i", src, "-an",
               "-vf", vf, "-frames:v", str(n)] + enc + [out]
    subprocess.run(cmd, check=True)
    if label in SHIFT:
        baixar(out, SHIFT[label])
    if label in ZOOM:
        aproximar(out, *ZOOM[label])
    from igualar import igualar          # v15: mesma luz/cor em todos os planos
    if os.path.exists(out.replace(".mp4", "_pre.mp4")):
        os.remove(out.replace(".mp4", "_pre.mp4"))
    igualar(out)
    if label in EXTRA:   # separa: n quadros no plano, o resto vira a "cauda" da fusão
        longo = out.replace(".mp4", "_longo.mp4"); os.replace(out, longo)
        k = n - EXTRA[label]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", longo, "-vf", f"trim=end_frame={k}", "-frames:v", str(k)] + enc + [out], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", longo, "-vf", f"trim=start_frame={k},setpts=PTS-STARTPTS"] + enc + [out.replace(".mp4", "_cauda.mp4")], check=True)
    open(out + ".ok", "w").close()
    print("ok", label, n, "quadros", flush=True)
    return out

os.makedirs("seg_final", exist_ok=True)
# os mais lentos (interpolação) primeiro
ordem = sorted(range(len(SHOTS)), key=lambda i: -(SHOTS[i][6] - SHOTS[i][5]) * (SHOTS[i][1] in ("video", "placa")))
CONCAT_ONLY = os.environ.get("CONCAT_ONLY")   # só junta os segmentos já prontos
ONLY = os.environ.get("ONLY")   # reconstrói só um plano (ex.: ONLY=gancho-blondie)
if ONLY:
    ordem = [i for i in ordem if SHOTS[i][0] in ONLY.split(",")]
if CONCAT_ONLY:
    ordem = []
with ThreadPoolExecutor(4) as ex:
    list(ex.map(lambda i: build(i, SHOTS[i]), ordem))

open("seg_final/lista.txt", "w").write("\n".join(f"file '{i:02d}.mp4'" for i in range(len(SHOTS))))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "seg_final/lista.txt",
                "-c:v", "libx264", "-crf", "16", "-g", "30", "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                "-movflags", "+faststart", "base_final.mp4"], check=True)  # v3
json.dump({"total": SHOTS[-1][6], "cuts": [{"shot": s[0], "start": s[5], "end": s[6]} for s in SHOTS]},
          open("cortes_final.json", "w"), indent=1)
print("pronto base_final.mp4")
