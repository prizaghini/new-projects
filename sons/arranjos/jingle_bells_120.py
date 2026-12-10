"""Arranjo próprio e animado de "Jingle Bells" (J. Pierpont, 1857, domínio público).
120 BPM, 42 batidas (21 s): 1 compasso de intro, refrão (8 compassos), final com sino.
Uso: python3 jingle_bells_120.py saida.mid"""
import sys, mido
TPB = 480; BPM = 120
mid = mido.MidiFile(ticks_per_beat=TPB)
def track(ch, program, name):
    t = mido.MidiTrack(); mid.tracks.append(t)
    t.append(mido.MetaMessage("track_name", name=name))
    if ch != 9: t.append(mido.Message("program_change", channel=ch, program=program))
    return t
events = {}  # track -> list of (start_beat, dur_beats, note, vel, ch)
def add(tr, start, dur, note, vel, ch): events.setdefault(id(tr), (tr, []))[1].append((start, dur, note, vel, ch))

meta = mido.MidiTrack(); mid.tracks.append(meta)
meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(BPM)))
mel = track(0, 9, "glockenspiel"); lead = track(1, 1, "piano melodia")
chords = track(2, 4, "piano eletrico acordes"); bass = track(3, 33, "baixo")
brass = track(4, 61, "metais"); drums = track(9, 0, "bateria")

C,D,E,F,G,A,B = 72,74,76,77,79,81,83
# Refrão (compassos 9-16 da canção = 1-4 + 13-16), em batidas: (nota, duração)
melody = [ (E,1),(E,1),(E,2), (E,1),(E,1),(E,2), (E,1),(G,1),(C,1.5),(D,.5), (E,4),
           (F,1),(F,1),(F,1.5),(F,.5), (F,1),(E,1),(E,1),(E,.5),(E,.5), (G,1),(G,1),(F,1),(D,1), (C,4) ]
INTRO = 4
t = INTRO
for n, d in melody:
    add(mel, t, d*0.9, n+12, 96, 0); add(lead, t, d*0.95, n, 92, 1); t += d
END = t  # batida 36
# Final: "hey!" dos metais + acorde final segurado
add(brass, END, 0.5, 79, 100, 4); add(brass, END, 0.5, 76, 100, 4); add(brass, END, 0.5, 72, 100, 4)
add(brass, END+1, 4.5, 84, 90, 4); add(brass, END+1, 4.5, 79, 90, 4); add(brass, END+1, 4.5, 76, 90, 4)
add(mel, END+1, 3, C+24, 100, 0)

# Harmonia por compasso (intro + 8 compassos + final)
prog = ["C","C","C","C","C","F","C","G7","C","C","C"]
CH = {"C":(48,[60,64,67]), "F":(53,[60,65,69]), "G7":(43,[59,62,65,67])}
for bar, name in enumerate(prog):
    b0 = bar*4; root, notes = CH[name]
    if b0 >= 42: break
    last = b0 >= END
    # baixo saltitante: tônica / quinta
    for i,(off,dn) in enumerate([(0,0),(1,7),(2,0),(3,7)]):
        if b0+off < 42 and not (last and off>0): add(bass, b0+off, 0.45 if not last else 4.5, root+dn-12+12, 100, 3)
    # piano no contratempo (as "e" de cada batida)
    if not last:
        for off in [0.5,1.5,2.5,3.5]:
            for n in notes: add(chords, b0+off, 0.25, n, 78, 2)
# Bateria (canal 10): bumbo 1 e 3, caixa 2 e 4, sinos em colcheias/semicolcheias
for b in range(0, 37):
    if b < INTRO:
        if b in (0,2): add(drums, b, .1, 36, 105, 9)
        for s in range(4): add(drums, b+s*.25, .1, 83, 70 if s%2 else 95, 9)
        if b == 3: [add(drums, b+s*.25, .1, 38, 60+s*12, 9) for s in range(4)]  # virada
        continue
    if b >= END: break
    add(drums, b, .1, 36 if b%2==0 else 38, 110 if b%2==0 else 100, 9)
    add(drums, b+.5, .1, 42, 70, 9)
    for s in range(4): add(drums, b+s*.25, .1, 83, 95 if s==0 else 65, 9)
    if (b-INTRO) % 8 == 7: add(drums, b+.5, .1, 38, 90, 9); add(drums, b+.75, .1, 38, 100, 9)
add(drums, END, .1, 49, 115, 9); add(drums, END, .1, 36, 115, 9)   # prato no "hey"
add(drums, END+1, .1, 57, 90, 9)

for tr, evs in events.values():
    msgs = []
    for s, d, n, v, ch in evs:
        msgs.append((round(s*TPB), 1, mido.Message("note_on", channel=ch, note=n, velocity=v)))
        msgs.append((round((s+d)*TPB), 0, mido.Message("note_off", channel=ch, note=n, velocity=0)))
    msgs.sort(key=lambda x: (x[0], x[1])); now = 0
    for tick, _, m in msgs:
        tr.append(m.copy(time=tick-now)); now = tick
mid.save(sys.argv[1] if len(sys.argv) > 1 else "jingle_bells_120.mid")
