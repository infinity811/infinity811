#!/usr/bin/env python3
"""Generates assets/stats-dark.svg and assets/stats-light.svg for the profile README.

Data source: GitHub GraphQL API with the workflow's GITHUB_TOKEN (public data only unless you pass a PAT).
No third-party service involved. Standard library only.

  GITHUB_TOKEN=... python3 scripts/gen_stats.py infinity811
  python3 scripts/gen_stats.py infinity811 --from-json seed.json     # offline render from a saved result
"""
import json, os, sys, urllib.request, html

HIDE_LANGS = {"HTML", "CSS", "Jupyter Notebook", "Makefile", "Dockerfile", "Shell"}   # byte counts for these mislead
LANG_COLORS = ["#58a6ff", "#a371f7", "#3fb950", "#d29922", "#f778ba"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Inter,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
THEMES = {
    "dark":  dict(card="#151b23", border="#30363d", text="#e6edf3", muted="#8b949e", a1="#58a6ff", a2="#a371f7", track="#262d38"),
    "light": dict(card="#f6f8fa", border="#d0d7de", text="#1f2328", muted="#59636e", a1="#0969da", a2="#8250df", track="#dde3ea"),
}
QUERY = """
query($login:String!){ user(login:$login){
  followers{totalCount}
  repositories(ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false, first:100){
    totalCount
    nodes{ stargazerCount languages(first:6, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name } } } }
  }
  contributionsCollection{ contributionCalendar{ totalContributions } }
} }"""

def fetch(login, token):
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-stats"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data: raise SystemExit(json.dumps(data["errors"]))
    u = data["data"]["user"]
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    return dict(followers=u["followers"]["totalCount"], repos=u["repositories"]["totalCount"],
                stars=sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
                contributions=u["contributionsCollection"]["contributionCalendar"]["totalContributions"], langs=langs)

def render(d, theme):
    T = THEMES[theme]; W, H = 830, 190
    langs = [(k, v) for k, v in sorted(d["langs"].items(), key=lambda kv: -kv[1]) if k not in HIDE_LANGS][:5]
    tot = sum(v for _, v in langs) or 1
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats">',
         f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="14" fill="{T["card"]}" stroke="{T["border"]}"/>',
         f'<text x="28" y="34" font-family="{MONO}" font-size="11" letter-spacing="1.6" fill="{T["a1"]}">GITHUB  ·  PUBLIC ACTIVITY</text>']
    items = [("contributions", "last 12 months"), ("repos", "public repositories"), ("stars", "stars earned"), ("followers", "followers")]
    for i, (k, lab) in enumerate(items):
        x = 28 + i * 200
        s.append(f'<text x="{x}" y="86" font-family="{SANS}" font-size="38" font-weight="750" fill="{T["text"]}" opacity="0">{d[k]:,}'
                 f'<animate attributeName="opacity" from="0" to="1" dur=".6s" begin="{i*.15:.2f}s" fill="freeze"/></text>'
                 f'<text x="{x}" y="108" font-family="{SANS}" font-size="13" fill="{T["muted"]}">{lab}</text>')
    # language bar
    bx, by, bw, bh = 28, 130, W - 56, 10
    s.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="5" fill="{T["track"]}"/>')
    s.append(f'<clipPath id="lb"><rect x="{bx}" y="{by}" width="0" height="{bh}" rx="5"><animate attributeName="width" from="0" to="{bw}" dur="1.2s" begin=".4s" fill="freeze"/></rect></clipPath><g clip-path="url(#lb)">')
    x = bx
    for i, (name, v) in enumerate(langs):
        w = bw * v / tot
        s.append(f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="{bh}" fill="{LANG_COLORS[i % 5]}"/>'); x += w
    s.append('</g>')
    lx = 28
    for i, (name, v) in enumerate(langs):
        label = f"{html.escape(name)} {100*v/tot:.0f}%"
        s.append(f'<circle cx="{lx+5}" cy="166" r="4.5" fill="{LANG_COLORS[i % 5]}"/><text x="{lx+16}" y="170" font-family="{SANS}" font-size="12.5" fill="{T["muted"]}">{label}</text>')
        lx += 16 + len(label) * 7.2 + 18
    s.append('</svg>')
    return "".join(s)

if __name__ == "__main__":
    login = sys.argv[1]
    if "--from-json" in sys.argv:
        d = json.load(open(sys.argv[sys.argv.index("--from-json") + 1]))
    else:
        d = fetch(login, os.environ["GITHUB_TOKEN"])
    os.makedirs(OUT, exist_ok=True)
    for th in THEMES:
        with open(os.path.join(OUT, f"stats-{th}.svg"), "w", encoding="utf-8") as f:
            f.write(render(d, th))
    print("wrote stats-dark.svg / stats-light.svg", {k: v for k, v in d.items() if k != "langs"}, list(d["langs"])[:5])
