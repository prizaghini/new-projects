"""Iguala luz e cor de todos os planos (v15): mede cada segmento e puxa para um alvo comum
(quente e uniforme). Planos frios (dentro do shed, TikTok) esquentam; os muito quentes (Natal) suavizam um pouco."""
import os, re, subprocess, sys

ALVO_Y, ALVO_U, ALVO_V = 92.0, 119.5, 135.5   # v16: menos claro

def medir(f):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", f, "-vf", "fps=2,signalstats,metadata=print:file=-",
                        "-f", "null", "-"], capture_output=True, text=True).stdout
    m = lambda k: (lambda v: sum(v) / len(v))([float(x) for x in re.findall(rf"lavfi.signalstats.{k}=([0-9.]+)", r)])
    return m("YAVG"), m("UAVG"), m("VAVG"), m("SATAVG")

def igualar(f):
    pre = f.replace(".mp4", "_pre.mp4")
    if not os.path.exists(pre):
        os.replace(f, pre)
    y, u, v, sat = medir(pre)
    forca = 0.5 if v > 139 else 1.0          # Natal: só metade do ajuste, para manter o clima
    du, dv = (ALVO_U - u) * forca, (ALVO_V - v) * forca
    k = max(0.85, min(1.08, ALVO_Y / y))
    s = 1.2 if sat < 9 else 1.0
    vf = (f"lutyuv=y='clip(val*{k:.4f},16,235)':u='clip(val+{du:.2f},16,240)':v='clip(val+{dv:.2f},16,240)',"
          f"eq=saturation={s},format=yuv420p")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-vf", vf, "-c:v", "libx264", "-crf", "16",
                    "-r", "30", f], check=True)
    print(f"{os.path.basename(f)}  Y {y:5.1f}  U {u:5.1f}  V {v:5.1f}  -> k {k:.3f} du {du:+.1f} dv {dv:+.1f} sat {s}", flush=True)

if __name__ == "__main__":
    for f in sys.argv[1:]:
        igualar(f)
