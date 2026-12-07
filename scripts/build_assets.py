#!/usr/bin/env python3
"""Generates the animated SVG assets for the profile README.
Pure standard library. Output goes to ../assets. Re-run after editing copy:  python3 scripts/build_assets.py
SVG animation is SMIL (no scripts, no external requests), which GitHub renders when the SVG is used via <img>.
"""
import math, os, re, random, html

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets")
ICONS = os.path.join(HERE, "icons")
os.makedirs(OUT, exist_ok=True)

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark":  dict(bg="#0d1117", card="#151b23", border="#30363d", text="#e6edf3", muted="#8b949e",
                  a1="#58a6ff", a2="#a371f7", chip="#1f2733", good="#3fb950", warn="#d29922"),
    "light": dict(bg="#ffffff", card="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e",
                  a1="#0969da", a2="#8250df", chip="#eaeef2", good="#1a7f37", warn="#9a6700"),
}

def esc(s): return html.escape(s, quote=True)
def write(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name, len(svg))

def kt(vals):  # keyTimes string
    return ";".join(f"{v:.4f}" for v in vals)

# ---------------------------------------------------------------- header banner (fixed dark: reads on light and dark pages)
def header():
    W, H = 830, 230
    rnd = random.Random(811)
    nodes = []
    for i in range(26):
        x, y = rnd.uniform(430, 820), rnd.uniform(14, H - 14)
        pts = [(x, y)]
        for _ in range(3):
            pts.append((min(822, max(420, x + rnd.uniform(-28, 28))), min(H - 8, max(8, y + rnd.uniform(-22, 22)))))
        pts.append(pts[0])
        nodes.append(dict(pts=pts, dur=rnd.choice([9, 11, 13, 15]), r=rnd.choice([1.8, 2.2, 2.8, 3.4])))
    edges = []
    for i, a in enumerate(nodes):
        ds = sorted(range(len(nodes)), key=lambda j: (nodes[j]["pts"][0][0] - a["pts"][0][0]) ** 2 + (nodes[j]["pts"][0][1] - a["pts"][0][1]) ** 2)
        for j in ds[1:3]:
            if (j, i) not in edges and i != j:
                edges.append((i, j))
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">',
         '<title id="t">Om Jodhpurkar: Forward-deployed engineer · ML engineer</title>',
         '<desc id="d">Animated banner with a slowly drifting neural-network graph.</desc>',
         '<defs>',
         '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0a0f1e"/><stop offset=".55" stop-color="#101a3a"/><stop offset="1" stop-color="#1b1442"/></linearGradient>',
         '<linearGradient id="role" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#7cc4ff"/><stop offset="1" stop-color="#b79cff"/></linearGradient>',
         '<linearGradient id="fadeR" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a0f1e" stop-opacity="1"/><stop offset=".5" stop-color="#0a0f1e" stop-opacity=".85"/><stop offset="1" stop-color="#0a0f1e" stop-opacity="0"/></linearGradient>',
         '<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#58a6ff" stop-opacity="0"/><stop offset=".5" stop-color="#8fb8ff" stop-opacity=".95"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></linearGradient>',
         f'<clipPath id="rc"><rect width="{W}" height="{H}" rx="16"/></clipPath>',
         '</defs>',
         f'<g clip-path="url(#rc)"><rect width="{W}" height="{H}" fill="url(#bg)"/>']
    # edges (endpoints follow node paths)
    for (i, j) in edges:
        a, b = nodes[i], nodes[j]
        dur = a["dur"]
        def vals(p, k): return ";".join(f"{q[k]:.1f}" for q in p["pts"])
        # both endpoints share a's duration so the lines stay attached
        b_ = dict(b); 
        s.append(f'<line x1="{a["pts"][0][0]:.1f}" y1="{a["pts"][0][1]:.1f}" x2="{b["pts"][0][0]:.1f}" y2="{b["pts"][0][1]:.1f}" stroke="#6ea8ff" stroke-opacity=".22" stroke-width="1">'
                 f'<animate attributeName="x1" dur="{dur}s" repeatCount="indefinite" values="{vals(a,0)}"/>'
                 f'<animate attributeName="y1" dur="{dur}s" repeatCount="indefinite" values="{vals(a,1)}"/>'
                 f'<animate attributeName="x2" dur="{dur}s" repeatCount="indefinite" values="{vals(b,0)}"/>'
                 f'<animate attributeName="y2" dur="{dur}s" repeatCount="indefinite" values="{vals(b,1)}"/></line>')
        # NOTE: x2/y2 use a's duration, so b's path is replayed at a's speed. Drawn nodes below use their own dur -> small drift, reads as organic.
    for n in nodes:
        p = n["pts"]; dur = n["dur"]
        s.append(f'<circle r="{n["r"]}" fill="#9cc4ff" fill-opacity=".85" cx="{p[0][0]:.1f}" cy="{p[0][1]:.1f}">'
                 f'<animate attributeName="cx" dur="{dur}s" repeatCount="indefinite" values="{";".join(f"{q[0]:.1f}" for q in p)}"/>'
                 f'<animate attributeName="cy" dur="{dur}s" repeatCount="indefinite" values="{";".join(f"{q[1]:.1f}" for q in p)}"/>'
                 f'<animate attributeName="fill-opacity" dur="{dur/2}s" repeatCount="indefinite" values=".35;.95;.35"/></circle>')
    # signal pulses travelling along a few edges
    for k, (i, j) in enumerate(edges[:6]):
        a, b = nodes[i]["pts"][0], nodes[j]["pts"][0]
        s.append(f'<circle r="2.4" fill="#d9c8ff"><animate attributeName="cx" values="{a[0]:.1f};{b[0]:.1f}" dur="{3+k*0.7:.1f}s" begin="{k*0.9:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="cy" values="{a[1]:.1f};{b[1]:.1f}" dur="{3+k*0.7:.1f}s" begin="{k*0.9:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values="0;1;0" dur="{3+k*0.7:.1f}s" begin="{k*0.9:.1f}s" repeatCount="indefinite"/></circle>')
    s.append(f'<rect width="520" height="{H}" fill="url(#fadeR)"/>')
    # text
    s.append(f'<g font-family="{SANS}">')
    s.append(f'<text x="44" y="64" font-family="{MONO}" font-size="13" fill="#8fa3c7" letter-spacing="2.2" opacity="0">SAN JOSE, CA'
             '<animate attributeName="opacity" from="0" to="1" dur=".8s" begin=".1s" fill="freeze"/></text>')
    s.append('<text x="44" y="126" font-size="58" font-weight="750" fill="#f1f5ff" letter-spacing="-1.5" opacity="0">Om Jodhpurkar'
             '<animate attributeName="opacity" from="0" to="1" dur=".9s" begin=".25s" fill="freeze"/>'
             '<animateTransform attributeName="transform" type="translate" from="0 14" to="0 0" dur=".9s" begin=".25s" fill="freeze"/></text>')
    s.append('<text x="45" y="168" font-size="23" font-weight="600" fill="url(#role)" opacity="0">Forward-deployed engineer · ML engineer'
             '<animate attributeName="opacity" from="0" to="1" dur=".9s" begin=".6s" fill="freeze"/>'
             '<animateTransform attributeName="transform" type="translate" from="0 12" to="0 0" dur=".9s" begin=".6s" fill="freeze"/></text>')
    s.append('</g>')
    s.append(f'<rect x="44" y="190" width="230" height="2.5" rx="1.25" fill="url(#sweep)" opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".6s" begin="1.1s" fill="freeze"/>'
             f'<animate attributeName="x" values="44;{W-280};44" dur="9s" begin="1.1s" repeatCount="indefinite"/></rect>')
    s.append(f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="16" fill="none" stroke="#2a3558"/></svg>')
    write("header.svg", "".join(s))

# ---------------------------------------------------------------- terminal (fixed dark)
def terminal():
    W, H = 830, 236
    cw, fs = 8.4, 14       # fixed char advance via textLength
    x0, line_h, y0 = 36, 31, 84
    total = 21.0
    script = [
        ("whoami", "Om Jodhpurkar — forward-deployed engineer · ML engineer"),
        ("cat focus.txt", "NLP · LLMs · interpretable models · on-device ML"),
        ("./ship --fast --with-users", "short feedback loops, real users, measurable outcomes"),
    ]
    seg = 6.4
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Terminal animation: whoami, focus, ship">',
         '<defs><linearGradient id="tb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b2230"/><stop offset="1" stop-color="#151b27"/></linearGradient>',
         '<clipPath id="w">' + f'<rect width="{W}" height="{H}" rx="12"/></clipPath>']
    clips = []
    elems = []
    for i, (cmd, out) in enumerate(script):
        t0 = 0.8 + i * seg
        ty = y0 + i * (line_h * 1.75)
        prompt_w = 2 * cw
        cmd_w = len(cmd) * cw
        out_w = len(out) * cw
        t_type = len(cmd) * 0.07
        a, b = t0 / total, (t0 + t_type) / total
        o0 = (t0 + t_type + 0.35) / total
        o1 = (t0 + t_type + 0.35 + len(out) * 0.018) / total
        end = 0.955
        clips.append(f'<clipPath id="c{i}"><rect x="{x0 + prompt_w}" y="{ty - 18}" width="0" height="26">'
                     f'<animate attributeName="width" values="0;0;{cmd_w:.1f};{cmd_w:.1f};0" keyTimes="{kt([0, a, b, end, 1])}" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>')
        clips.append(f'<clipPath id="o{i}"><rect x="{x0 + prompt_w}" y="{ty + 4}" width="0" height="26">'
                     f'<animate attributeName="width" values="0;0;{out_w:.1f};{out_w:.1f};0" keyTimes="{kt([0, o0, o1, end, 1])}" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>')
        elems.append(f'<text x="{x0}" y="{ty}" font-family="{MONO}" font-size="{fs}" fill="#7ee787" textLength="{cw:.1f}" lengthAdjust="spacing" opacity="0">$'
                     f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="{kt([0, a, a + 0.0001, end, 1])}" dur="{total}s" repeatCount="indefinite"/></text>')
        elems.append(f'<g clip-path="url(#c{i})"><text x="{x0 + prompt_w}" y="{ty}" font-family="{MONO}" font-size="{fs}" fill="#e6edf3" textLength="{cmd_w:.1f}" lengthAdjust="spacing" xml:space="preserve">{esc(cmd)}</text></g>')
        elems.append(f'<g clip-path="url(#o{i})"><text x="{x0 + prompt_w}" y="{ty + 22}" font-family="{MONO}" font-size="{fs}" fill="{"#79c0ff" if i == 0 else "#9aa7b8"}" textLength="{out_w:.1f}" lengthAdjust="spacing" xml:space="preserve">{esc(out)}</text></g>')
        # cursor: active from start of typing until next line starts typing
        nxt = (0.8 + (i + 1) * seg) / total if i < len(script) - 1 else 0.93
        elems.append(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt([0, a, a + 0.0001, nxt, nxt + 0.0001, 1])}" dur="{total}s" repeatCount="indefinite" calcMode="discrete"/>'
                     f'<rect y="{ty - 14}" width="{cw:.1f}" height="18" fill="#c9d1d9" x="{x0 + prompt_w}"><animate attributeName="x" values="{x0 + prompt_w};{x0 + prompt_w};{x0 + prompt_w + cmd_w:.1f};{x0 + prompt_w + cmd_w:.1f}" keyTimes="{kt([0, a, b, 1])}" dur="{total}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite" calcMode="discrete"/></rect></g>')
    s.append("".join(clips) + '</defs>')
    s.append(f'<g clip-path="url(#w)"><rect width="{W}" height="{H}" fill="#0f141c"/><rect width="{W}" height="40" fill="url(#tb)"/>')
    s.append('<circle cx="24" cy="20" r="6" fill="#ff5f56"/><circle cx="44" cy="20" r="6" fill="#ffbd2e"/><circle cx="64" cy="20" r="6" fill="#27c93f"/>')
    s.append(f'<text x="{W/2}" y="25" text-anchor="middle" font-family="{MONO}" font-size="12" fill="#6e7a8c">om — zsh — 80×24</text>')
    s.append("".join(elems))
    s.append(f'</g><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="#2a3140"/></svg>')
    write("terminal.svg", "".join(s))

# ---------------------------------------------------------------- project cards
def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur:
            lines.append(cur); cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur: lines.append(cur)
    return lines

def chips(items, x, y, T, fs=11.5):
    out, cx = [], x
    for it in items:
        w = len(it) * (fs * 0.62) + 18
        out.append(f'<rect x="{cx:.1f}" y="{y}" width="{w:.1f}" height="22" rx="11" fill="{T["chip"]}" stroke="{T["border"]}"/>'
                   f'<text x="{cx + w/2:.1f}" y="{y + 15}" text-anchor="middle" font-family="{MONO}" font-size="{fs}" fill="{T["muted"]}">{esc(it)}</text>')
        cx += w + 8
    return "".join(out)

def viz_promptlee(x, y, T):
    g = [f'<g transform="translate({x},{y})">',
         f'<rect width="206" height="112" rx="10" fill="{T["bg"]}" stroke="{T["border"]}"/>',
         f'<rect width="206" height="22" rx="10" fill="{T["chip"]}"/><rect y="12" width="206" height="10" fill="{T["chip"]}"/>',
         f'<circle cx="12" cy="11" r="3" fill="{T["muted"]}" opacity=".6"/><circle cx="23" cy="11" r="3" fill="{T["muted"]}" opacity=".6"/><circle cx="34" cy="11" r="3" fill="{T["muted"]}" opacity=".6"/>']
    widths = [118, 150, 96, 132]
    for i, w in enumerate(widths):
        yy = 36 + i * 17
        g.append(f'<text x="10" y="{yy+8}" font-family="{MONO}" font-size="9" fill="{T["muted"]}" opacity=".7">{i+1}</text>')
        g.append(f'<rect x="26" y="{yy}" height="8" rx="4" fill="{T["a1"]}" opacity=".55" width="0"><animate attributeName="width" values="0;{w};{w};0" keyTimes="0;.25;.9;1" dur="7s" begin="{i*0.35:.2f}s" repeatCount="indefinite"/></rect>')
    # an "issue" underline that resolves
    g.append(f'<rect x="26" y="{36+2*17+11}" height="2" width="96" fill="{T["warn"]}" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.28;.35;.5;.56;1" dur="7s" repeatCount="indefinite"/></rect>')
    # score ring
    g.append(f'<g transform="translate(168,84)"><circle r="14" fill="none" stroke="{T["border"]}" stroke-width="4"/>'
             f'<circle r="14" fill="none" stroke="{T["good"]}" stroke-width="4" stroke-linecap="round" stroke-dasharray="88" stroke-dashoffset="88" transform="rotate(-90)">'
             f'<animate attributeName="stroke-dashoffset" values="88;88;22;22;88" keyTimes="0;.3;.55;.9;1" dur="7s" repeatCount="indefinite"/></circle>'
             f'<path d="M-5 0 L-1.5 3.5 L5.5 -3.5" fill="none" stroke="{T["good"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" opacity="0">'
             f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.5;.6;.9;1" dur="7s" repeatCount="indefinite"/></path></g>')
    g.append('</g>')
    return "".join(g)

def viz_depression(x, y, T):
    g = [f'<g transform="translate({x},{y})">',
         f'<rect width="206" height="112" rx="10" fill="{T["bg"]}" stroke="{T["border"]}"/>']
    rnd = random.Random(7)
    for i in range(34):
        bx = 12 + i * 5.5
        base = rnd.uniform(6, 22)
        hs = ";".join(f"{max(3, base * rnd.uniform(.35, 1.6)):.1f}" for _ in range(4)) 
        h0 = hs.split(";")[0]
        g.append(f'<rect x="{bx:.1f}" width="3" rx="1.5" fill="{T["a1"]}" opacity=".8" y="30" height="{h0}">'
                 f'<animate attributeName="height" values="{hs};{h0}" dur="{rnd.choice([1.6,2.0,2.4])}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="{";".join(f"{30 - float(v)/2:.1f}" for v in hs.split(";"))};{30 - float(h0)/2:.1f}" dur="{0}s" repeatCount="indefinite"/></rect>'.replace('dur="0s"', 'dur="2s"'))
    g.append(f'<text x="12" y="62" font-family="{MONO}" font-size="9" fill="{T["muted"]}">audio  ⊕  text → fused</text>')
    toks = ["I", "feel", "very", "tired", "uh"]
    cx = 12
    for i, tk in enumerate(toks):
        w = len(tk) * 6.2 + 12
        g.append(f'<rect x="{cx:.1f}" y="72" width="{w:.1f}" height="22" rx="5" fill="{T["a2"]}" opacity=".15"><animate attributeName="opacity" values=".12;{[.7,.25,.45,.85,.2][i]};.12" dur="{2.4+i*.3:.1f}s" repeatCount="indefinite"/></rect>'
                 f'<text x="{cx + w/2:.1f}" y="87" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{T["text"]}">{esc(tk)}</text>')
        cx += w + 4
    g.append('</g>')
    return "".join(g)

def viz_focus(x, y, T):
    g = [f'<g transform="translate({x},{y})">',
         f'<rect width="206" height="112" rx="10" fill="{T["bg"]}" stroke="{T["border"]}"/>']
    # face-mesh-ish dots
    cx, cy = 76, 48
    rnd = random.Random(3)
    pts = []
    for ring, (rx, ry, n) in enumerate([(28, 34, 18), (19, 23, 12), (9, 12, 6)]):
        for k in range(n):
            ang = 2 * math.pi * k / n + ring * .3
            pts.append((cx + rx * math.cos(ang), cy + ry * math.sin(ang)))
    for (px, py) in pts:
        g.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.7" fill="{T["a1"]}" opacity=".8"><animate attributeName="opacity" values=".35;1;.35" dur="{rnd.uniform(1.8,3.2):.1f}s" begin="{rnd.uniform(0,2):.1f}s" repeatCount="indefinite"/></circle>')
    g.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;5 -3;-4 2;0 0" dur="6s" repeatCount="indefinite"/>'
             f'<rect x="{cx-34}" y="{cy-39}" width="68" height="78" rx="14" fill="none" stroke="{T["good"]}" stroke-width="1.5" stroke-dasharray="6 5"/></g>')
    # pomodoro ring
    g.append(f'<g transform="translate(160,56)"><circle r="22" fill="none" stroke="{T["border"]}" stroke-width="5"/>'
             f'<circle r="22" fill="none" stroke="{T["a2"]}" stroke-width="5" stroke-linecap="round" stroke-dasharray="138.2" stroke-dashoffset="138.2" transform="rotate(-90)"><animate attributeName="stroke-dashoffset" values="138.2;0" dur="8s" repeatCount="indefinite"/></circle>'
             f'<text y="4" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{T["text"]}">focus</text></g>')
    g.append(f'<text x="12" y="104" font-family="{MONO}" font-size="9" fill="{T["muted"]}">on-device · nothing uploaded</text>')
    g.append('</g>')
    return "".join(g)

def card(name, title, kicker, desc, tech, metric, viz, theme):
    T = THEMES[theme]
    W, H = 830, 190
    desc_lines = wrap(desc, 62)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{esc(title)}: {esc(desc)}">',
         '<defs><linearGradient id="ac" x1="0" y1="0" x2="0" y2="1">'
         f'<stop offset="0" stop-color="{T["a1"]}"/><stop offset="1" stop-color="{T["a2"]}"/></linearGradient></defs>',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{T["card"]}" stroke="{T["border"]}"/>',
         f'<rect x="0" y="22" width="4" height="0" rx="2" fill="url(#ac)"><animate attributeName="height" from="0" to="{H-44}" dur=".9s" fill="freeze"/></rect>',
         f'<text x="28" y="34" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{T["a1"]}">{esc(kicker)}</text>',
         f'<text x="28" y="62" font-family="{SANS}" font-size="22" font-weight="700" fill="{T["text"]}">{esc(title)}</text>']
    for i, ln in enumerate(desc_lines):
        s.append(f'<text x="28" y="{86 + i*19}" font-family="{SANS}" font-size="14" fill="{T["muted"]}">{esc(ln)}</text>')
    if metric:
        s.append(chips([metric], 28, 118, T, fs=11.5).replace(T["muted"], T["good"]))
    s.append(chips(tech, 28, H - 38, T))
    s.append(viz(W - 206 - 24, (H - 112) // 2, T))
    s.append('</svg>')
    write(f"card-{name}-{theme}.svg", "".join(s))

# ---------------------------------------------------------------- stack with embedded simple-icons (CC0) paths
def icon_path(slug):
    p = os.path.join(ICONS, slug + ".svg")
    if not os.path.exists(p): return None
    m = re.search(r'<path d="([^"]+)"', open(p, encoding="utf-8").read())
    return m.group(1) if m else None

STACK = [
    ("CORE",        [("Python", "python"), ("PyTorch", "pytorch"), ("scikit-learn", "scikitlearn"), ("SQL · Postgres", "postgresql")]),
    ("LLM · NLP",   [("Transformers · BERT", None), ("OpenAI API", "openai"), ("LangChain", "langchain")]),
    ("DATA · INFRA",[("AWS", "amazonaws"), ("Docker", "docker"), ("MLflow", "mlflow")]),
    ("WEB",         [("TypeScript", "typescript"), ("Next.js", "nextdotjs"), ("Django", "django")]),
]

def stack(theme):
    T = THEMES[theme]
    W = 830; row_h = 46; H = 24 + row_h * len(STACK)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack: Python, PyTorch, scikit-learn, Postgres, Transformers, OpenAI API, LangChain, AWS, Docker, MLflow, TypeScript, Next.js, Django">']
    n = 0
    for r, (label, items) in enumerate(STACK):
        y = 12 + r * row_h
        s.append(f'<text x="4" y="{y+24}" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{T["muted"]}">{label}</text>')
        x = 150
        for name, slug in items:
            d = icon_path(slug) if slug else None
            w = len(name) * 8.8 + (48 if d else 34)
            delay = 0.12 * n; n += 1
            s.append(f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" dur=".5s" begin="{delay:.2f}s" fill="freeze"/>'
                     f'<animateTransform attributeName="transform" type="translate" from="0 6" to="0 0" dur=".5s" begin="{delay:.2f}s" fill="freeze"/>'
                     f'<rect x="{x}" y="{y}" width="{w:.1f}" height="34" rx="10" fill="{T["card"]}" stroke="{T["border"]}"/>')
            tx = x + 14
            if d:
                s.append(f'<g transform="translate({x+12},{y+9}) scale(.67)"><path d="{d}" fill="{T["a1"]}"/></g>')
                tx = x + 36
            else:
                s.append(f'<circle cx="{x+16}" cy="{y+17}" r="3.2" fill="{T["a2"]}"/>'); tx = x + 28
            s.append(f'<text x="{tx}" y="{y+22}" font-family="{SANS}" font-size="14" font-weight="560" fill="{T["text"]}">{esc(name)}</text></g>')
            x += w + 10
    s.append('</svg>')
    write(f"stack-{theme}.svg", "".join(s))

# ---------------------------------------------------------------- rotating quotes
QUOTES = [
    ("All models are wrong, but some are useful.", "George E. P. Box"),
    ("The best way to predict the future is to invent it.", "Alan Kay"),
    ("Make it work, make it right, make it fast.", "Kent Beck"),
    ("Simplicity is prerequisite for reliability.", "Edsger W. Dijkstra"),
    ("Programs must be written for people to read, and only incidentally for machines to execute.", "Abelson & Sussman, SICP"),
]

def quotes(theme):
    T = THEMES[theme]
    W, H = 830, 128
    per = 6.0; total = per * len(QUOTES)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Rotating quotes about models, building and simplicity">',
         f'<text x="22" y="86" font-family="Georgia,\'Times New Roman\',serif" font-size="96" fill="{T["a2"]}" opacity=".35">“</text>']
    for i, (q, who) in enumerate(QUOTES):
        a = i / len(QUOTES); b = (i + 1) / len(QUOTES); f = 0.03
        keys = [0, max(0, a - 0.0001), a + f, b - f, min(1, b), 1] if i else [0, a + f, b - f, b, 1]
        if i == 0:
            vals, ks = "0;1;1;0;0", [0, a + f, b - f, b, 1]
        else:
            vals, ks = "0;0;1;1;0;0", [0, a, a + f, b - f, b, 1]
        # first quote is visible immediately (static fallback if animation unsupported = quote 1)
        lines = wrap(q, 74)
        txt = []
        for k, ln in enumerate(lines):
            txt.append(f'<text x="86" y="{58 + k*26 - (13 if len(lines)>1 else 0)}" font-family="{SANS}" font-size="21" font-style="italic" fill="{T["text"]}">{esc(ln)}</text>')
        y_a = 58 + (len(lines) - 1) * 26 - (13 if len(lines) > 1 else 0) + 30
        txt.append(f'<text x="86" y="{y_a}" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{T["a1"]}">— {esc(who)}</text>')
        init = "1" if i == 0 else "0"
        s.append(f'<g opacity="{init}"><animate attributeName="opacity" values="{vals}" keyTimes="{kt(ks)}" dur="{total}s" repeatCount="indefinite"/>{"".join(txt)}</g>')
    # progress dots
    for i in range(len(QUOTES)):
        a = i / len(QUOTES); b = (i + 1) / len(QUOTES)
        s.append(f'<circle cx="{86 + i*14}" cy="{H-14}" r="3" fill="{T["border"]}"/>'
                 f'<circle cx="{86 + i*14}" cy="{H-14}" r="3" fill="{T["a1"]}" opacity="{1 if i==0 else 0}"><animate attributeName="opacity" values="{"1;1;0;0" if i==0 else "0;0;1;1;0;0"}" keyTimes="{kt([0, b, b+0.0001, 1] if i==0 else [0, a, a+0.0001, b, b+0.0001, 1])}" dur="{total}s" repeatCount="indefinite" calcMode="discrete"/></circle>')
    s.append('</svg>')
    write(f"quote-{theme}.svg", "".join(s))

# ---------------------------------------------------------------- contact pills
def pill(name, label, slug, theme):
    T = THEMES[theme]
    d = icon_path(slug)
    w = len(label) * 8.6 + 64
    H = 44
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{H}" viewBox="0 0 {w:.0f} {H}" role="img" aria-label="{esc(label)}">',
         f'<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{T["a1"]}"/><stop offset="1" stop-color="{T["a2"]}"/></linearGradient></defs>',
         f'<rect x="1" y="1" width="{w-2:.0f}" height="{H-2}" rx="22" fill="{T["card"]}" stroke="url(#g)" stroke-width="1.5"/>',
         f'<g transform="translate(18,12) scale(.83)"><path d="{d}" fill="{T["a1"]}"/></g>',
         f'<text x="46" y="27" font-family="{SANS}" font-size="14.5" font-weight="620" fill="{T["text"]}">{esc(label)}</text>',
         f'<rect x="1" y="1" width="{w-2:.0f}" height="{H-2}" rx="22" fill="url(#g)" opacity="0"><animate attributeName="opacity" values="0;.14;0" dur="4s" repeatCount="indefinite"/></rect></svg>']
    write(f"btn-{name}-{theme}.svg", "".join(s))

if __name__ == "__main__":
    header(); terminal()
    for th in THEMES:
        card("promptlee", "Promptlee", "PROMPT QUALITY EDITOR  ·  LIVE",
             "Real-time analysis and scoring for LLM prompts, with a one-click AI rewrite. Built for people who ship with AI.",
             ["TypeScript", "Next.js", "LLM"], None, viz_promptlee, th)
        card("depression", "Multimodal depression detection", "RESEARCH  ·  USC CSCI-554 TEAM PROJECT",
             "Interpretable audio + text Transformer, with attention heatmaps showing what drives each prediction.",
             ["Python", "PyTorch", "BERT"], "F1 0.82 vs 0.71 baseline (EATD)  ·  75.8% vs 73.9% (DAIC-WOZ)", viz_depression, th)
        card("focus", "Focus Monitor", "OPEN SOURCE  ·  PRIVACY-FIRST",
             "Webcam focus, posture and drowsiness tracking that runs entirely on-device, in a single HTML file.",
             ["MediaPipe", "Web Audio", "JavaScript"], None, viz_focus, th)
        stack(th); quotes(th)
        pill("linkedin", "LinkedIn", "linkedin", th)
        pill("email", "Email", "gmail", th)
