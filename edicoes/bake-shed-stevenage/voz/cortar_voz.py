# Corta pausas longas da narração e remapeia os tempos das palavras.
import json, re, subprocess
SRC = "../../../brutos/bake-shed-stevenage/voiceover.m4a"
log = subprocess.run(["ffmpeg","-v","info","-i","audio16k.wav","-af","silencedetect=n=-38dB:d=0.3","-f","null","-"],
                     capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
DUR = 83.774
KEEP_EDGE = 0.14   # mantém um pouco de respiro em cada lado
cuts = []
for s, e in zip(st, en):
    if s < 0.2:                      # silêncio inicial
        cuts.append((0.0, e - 0.06)); continue
    if e > DUR - 0.2:                # silêncio final
        cuts.append((s + 0.35, DUR)); continue
    if e - s > 2*KEEP_EDGE + 0.05:
        cuts.append((s + KEEP_EDGE, e - KEEP_EDGE))
keep, t = [], 0.0
for a, b in cuts:
    if a > t: keep.append((t, a))
    t = b
if t < DUR: keep.append((t, DUR))
def remap(x):
    acc = 0.0
    for a, b in keep:
        if x < a: return acc
        if x <= b: return acc + (x - a)
        acc += b - a
    return acc
parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-0.02:.3f}:d=0.02[a{i}];" for i,(a,b) in enumerate(keep))
fc = parts + "".join(f"[a{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]"
subprocess.run(["ffmpeg","-y","-v","error","-i",SRC,"-filter_complex",fc,"-map","[out]","-ar","48000","voz_cortada.wav"], check=True)
json.dump({"keep": keep, "total": sum(b-a for a,b in keep)}, open("cortes_voz.json","w"), indent=1)
print("total", round(sum(b-a for a,b in keep),2), "segmentos", len(keep))
# palavras (com correções do que o Whisper ouviu errado)
d = json.load(open("palavras.json"))
words = []
for s in d["transcription"]:
    t = s["text"]
    if not t.strip(): continue
    words.append([t, remap(s["offsets"]["from"]/1000), remap(s["offsets"]["to"]/1000)])
json.dump(words, open("palavras_remap.json","w"))
