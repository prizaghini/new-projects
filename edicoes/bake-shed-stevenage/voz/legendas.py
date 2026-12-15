# Gera legenda.json (palavra por palavra) a partir do Whisper, com as correções do que ele ouviu errado.
import json, re
d = json.load(open("palavras2.json"))
w = []
for s in d["transcription"]:
    t = s["text"]; a = s["offsets"]["from"]/1000; b = s["offsets"]["to"]/1000
    if not t.strip(): continue
    if t.strip() in (".", ",", "?", "...", '"', '."', '",'):
        if w and t.strip() in (".", "?", "...", '."', ","): w[-1][3] = True
        continue
    if not t.startswith(" ") and w: w[-1][0] += t; w[-1][2] = b
    else: w.append([t.strip(), a, b, False])
fix = {}
w[23] = ["Stevenage", w[23][1], w[24][2], True]; w[24] = None
w[25] = ["Flora's", w[25][1], w[25][2], False]
w[33] = ["thought", 11.35, 12.02, True]; w.insert(34, ["okay", 12.10, 12.45, True])
w = [x for x in w if x]
def find(word, start):
    for i in range(start, len(w)):
        if w[i][0].lower() == word: return i
    raise KeyError(word)
i = find("stressed", 0); w[i][0] = "dressed"
i = find("free", i); w.pop(i-1) if w[i-1][0] == "a" else None
i = find("with", find("somewhere", 0)); w[i][0] = "if"; w[i+1][0] = "you're"; w.insert(i+2, ["a", w[i+1][2]-0.08, w[i+1][2], False])
# grupos curtos: até 3 palavras, quebra em pausa > 0.22 s ou fim de frase
ends = {"you","Bakes","myself","there","lost","armchair","photo","it","way","cakes","blondie","packed","no","sorry","this","pay","code","bag","go","cake","somewhere","owner","you'","service","feel"}
groups, cur = [], []
brk = False
for k, (t, a, b, end) in enumerate(w):
    if cur and (brk or len(cur) == 3 or a - cur[-1][2] > 0.22):
        groups.append(cur); cur = []
    cur.append([t, round(a, 3), round(b, 3)]); brk = end
groups.append(cur)
json.dump(groups, open("legenda.json", "w"))
print(len(w), "palavras,", len(groups), "grupos")
print(" / ".join(" ".join(x[0] for x in g) for g in groups))
