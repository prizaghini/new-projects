"""Gera hf/index.html da versão final (com a narração da Cilla): legenda palavra por palavra,
rótulos de marketing e cartão final, cronometrados pela voz."""
import json, html

DUR = 65.267        # v8: frase-gancho na velocidade normal
OFF = 4.042         # tudo depois da frase-gancho foi empurrado
HOOK = 4.23 + OFF
CAPTIONS = False    # v3: Cilla pediu sem legenda
groups = json.load(open("voz/legenda.json")) if CAPTIONS else []

LESSONS = [  # (início, fim, texto)
    (8.08 + OFF, 12.52 + OFF, "Word of mouth, online"),
    (16.02 + OFF, 20.18 + OFF, "Easy to find"),
    (20.18 + OFF, 26.70 + OFF, "Something to do, not just buy"),
    (29.90 + OFF, 33.37 + OFF, "Made to be shared"),
    (36.95 + OFF, 42.75 + OFF, "Clear prices, lovely packaging"),
    (42.78 + OFF, 47.08 + OFF, "Effortless to pay"),
]
END_START, END_TEXT, END_CTA = 52.70 + OFF, 54.05 + OFF, 57.90 + OFF  # foto limpa 51.32-52.70

cap_html, cap_js = [], []
for gi, g in enumerate(groups):
    start = g[0][1]
    nxt = groups[gi + 1][0][1] if gi + 1 < len(groups) else DUR
    end = min(nxt, g[-1][2] + 0.6)
    words = "".join(f'<span class="w" id="c{gi}w{wi}">{html.escape(w[0])}</span> ' for wi, w in enumerate(g)).strip()
    cap_html.append(f'      <div class="cap" id="c{gi}">{words}</div>')
    cap_js.append(f'      tl.set("#c{gi}", {{ autoAlpha: 1 }}, {start:.3f});')
    cap_js.append(f'      tl.fromTo("#c{gi}", {{ scale: 0.9 }}, {{ scale: 1, duration: 0.12, ease: "power2.out" }}, {start:.3f});')
    for wi, w in enumerate(g):
        cap_js.append(f'      tl.set("#c{gi}w{wi}", {{ color: "#E78FD3" }}, {w[1]:.3f});')
        if wi + 1 < len(g):
            cap_js.append(f'      tl.set("#c{gi}w{wi}", {{ color: "#ffffff" }}, {g[wi+1][1]:.3f});')
    cap_js.append(f'      tl.set("#c{gi}", {{ autoAlpha: 0 }}, {end:.3f});')

les_html, les_js = [], []
for i, (s, e, t) in enumerate(LESSONS, 1):
    les_html.append(f'      <div id="l{i}" class="lesson clip" data-start="{s}" data-duration="{e - s:.3f}" data-track-index="2"><div class="label">{html.escape(t)}</div></div>')
    les_js.append(f'      tl.fromTo("#l{i} .label", {{ x: -40, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {s});')
    les_js.append(f'      tl.to("#l{i}", {{ y: -20, opacity: 0, duration: 0.2, ease: "power2.in" }}, {e - 0.2:.3f});')

page = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      :root {{
        --cream: #fff4e0;
        --pink: #E78FD3;
        --grad: linear-gradient(90deg, #7F7DF0 0%, #DC8ADA 100%);
        --font-display: "Montserrat";
      }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: var(--font-display); }}
      #base {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}

      /* Gancho: terço superior */
      #hook {{ position: absolute; inset: 0; }}
      #hook-shade {{ position: absolute; left: 0; top: 0; width: 1080px; height: 900px;
        background: linear-gradient(180deg, rgba(20,10,30,0.72) 0%, rgba(20,10,30,0.4) 60%, rgba(20,10,30,0) 100%); }}
      #hook-box {{ position: absolute; left: 80px; top: 250px; width: 920px; }}
      .big {{ color: var(--cream); font-weight: 900; font-size: 104px; line-height: 0.95; letter-spacing: -0.01em;
        text-transform: uppercase; text-shadow: 0 6px 28px rgba(10,4,20,0.6); }}
      .pink {{ color: var(--pink); }}

      /* Lições: pílula em gradiente no topo */
      .lesson {{ position: absolute; left: 70px; top: 250px; }}
      .label {{ display: inline-block; background: var(--grad); color: #fff; font-weight: 800; font-size: 46px; letter-spacing: 0.01em;
        padding: 16px 30px; border-radius: 44px; text-shadow: 0 1px 6px rgba(40,20,80,0.45);
        box-shadow: 0 6px 20px rgba(20,10,40,0.35); }}

      /* Legenda palavra por palavra */
      #caps {{ position: absolute; left: 60px; top: 1330px; width: 960px; height: 220px; }}
      .cap {{ position: absolute; left: 0; top: 0; width: 960px; text-align: center; visibility: hidden; opacity: 0;
        font-weight: 900; font-size: 78px; line-height: 1.05; text-transform: uppercase; letter-spacing: -0.005em;
        color: #fff; transform-origin: 50% 50%;
        text-shadow: 0 0 2px #1a0d28, 0 4px 0 rgba(26,13,40,0.85), 0 8px 26px rgba(10,4,20,0.7); }}
      .w {{ color: rgba(255,255,255,0.55); }}
      .w.said {{ color: #fff; }}
      .w.on {{ color: var(--pink); }}

      /* Final */
      #end {{ position: absolute; inset: 0; }}
      #end-shade {{ position: absolute; inset: 0;  /* v17: texto no meio, escurece a faixa central */
        background: linear-gradient(180deg, rgba(20,10,30,0.15) 0%, rgba(20,10,30,0.72) 34%, rgba(20,10,30,0.72) 64%, rgba(20,10,30,0.15) 100%); }}
      #end-box {{ position: absolute; left: 80px; top: 50%; transform: translateY(-50%); width: 920px; text-align: center; }}
      .kicker {{ display: inline-block; background: var(--grad); color: #fff; font-weight: 800; font-size: 34px;
        letter-spacing: 0.08em; text-transform: uppercase; padding: 10px 24px; border-radius: 30px; margin-bottom: 22px;
        text-shadow: 0 1px 6px rgba(40,20,80,0.45); }}
      #cta {{ margin-top: 34px; margin-bottom: 0; }}
      #fade-out {{ position: absolute; inset: 0; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <video id="base" class="clip" src="assets/base_final.mp4" muted playsinline
        data-start="0" data-duration="{DUR}" data-track-index="0"></video>

      <div id="hook" class="clip" data-start="0" data-duration="{HOOK}" data-track-index="1">
        <div id="hook-shade"></div>
        <div id="hook-box"><div class="kicker">Customer experience, unpacked</div><div class="big" id="hb1">Small<br />business<br /><span class="pink">owner?</span></div><div class="big" id="hb2" style="position:absolute;left:0;top:60px;opacity:0">A marketing<br />lesson from a<br /><span class="pink">cake shed</span></div></div>
      </div>

{chr(10).join(les_html)}

      <div id="end" class="clip" data-start="{END_START}" data-duration="{DUR - END_START:.3f}" data-track-index="1">
        <div id="end-shade"></div>
        <div id="end-box"><div id="end-kick" class="kicker">The lesson</div><div id="end-big" class="big">People buy<br />how you make<br />them <span class="pink">feel</span></div><div id="cta" class="kicker">Save this for later</div></div>
      </div>

      <div id="caps" class="clip" data-start="0" data-duration="{DUR}" data-track-index="4">
{chr(10).join(cap_html)}
      </div>

      <div id="fade-out" class="clip" data-start="{DUR - 0.8:.3f}" data-duration="0.8" data-track-index="6" style="opacity:0"></div>
    </div>

    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});

      // Gancho
      tl.fromTo("#hook-shade", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0);
      tl.fromTo("#hook-box", {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, 0.1);
      tl.to("#hook", {{ opacity: 0, duration: 0.2, ease: "power2.in" }}, {HOOK - 0.2:.3f});
      tl.fromTo("#hb1", {{ scale: 1.08 }}, {{ scale: 1, duration: 0.4, ease: "power3.out" }}, 0.1);
      tl.to("#hb1", {{ opacity: 0, duration: 0.15 }}, {OFF - 0.15:.3f});
      tl.fromTo("#hb2", {{ y: 30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {OFF:.3f});

      // Rótulos de marketing
{chr(10).join(les_js)}

      // Final
      tl.fromTo("#end-shade", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.5 }}, {END_TEXT - 0.2});  // v22: tudo entra junto
      tl.fromTo("#end-kick", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }}, {END_TEXT});
      tl.fromTo("#end-big", {{ scale: 0.92, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.5, ease: "power3.out" }}, {END_TEXT});
      tl.fromTo("#cta", {{ y: 20, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "back.out(2)" }}, {END_CTA});
      tl.fromTo("#fade-out", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.8, ease: "power1.in" }}, {DUR - 0.8:.3f});

      // Legenda (sincronizada com a voz)
{chr(10).join(cap_js)}

      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""
open("hf/index.html", "w").write(page)
print("hf/index.html gerado:", len(groups), "grupos de legenda")
