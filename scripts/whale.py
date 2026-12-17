"""Gera o gráfico de contribuições com uma baleia nadando (tema oceano).

Uso no GitHub Actions: GITHUB_TOKEN e GH_USER no ambiente.
Para testar sem internet: python whale.py dados.json
"""
import json, os, sys, random, urllib.request

USER = os.environ.get("GH_USER", "ESTURRARI")
OUT = os.environ.get("OUT_DIR", "dist")

def fetch():
    q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount weekday}}}}}}',
         "variables": {"u": USER}}
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps(q).encode(),
                                 headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["data"]["user"]["contributionsCollection"]["contributionCalendar"]

cal = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else fetch()
weeks = cal["weeks"]
total = cal["totalContributions"]

CELL, GAP, PADX, TOP = 12, 3, 40, 74
W = PADX * 2 + len(weeks) * (CELL + GAP) - GAP
H = TOP + 7 * (CELL + GAP) + 56
LEVELS = ["#13274d", "#1f4c86", "#2f6fb5", "#5f9fdb", "#a9d6e5"]
DUR = 16  # segundos para a baleia atravessar

counts = [d["contributionCount"] for w in weeks for d in w["contributionDays"]]
mx = max(counts) if counts else 0
def level(c):
    if c == 0 or mx == 0: return 0
    return min(4, 1 + int(3 * c / mx + 0.5)) if mx > 3 else min(4, c)

cells = []
for wi, w in enumerate(weeks):
    x = PADX + wi * (CELL + GAP)
    # momento em que a baleia passa por esta coluna (0 a 1 do ciclo)
    pt = min(.97, max(.02, (x - 60 + 170) / (W + 190)))
    k0, k2 = max(0.001, pt - .015), min(.999, pt + .07)
    for d in w["contributionDays"]:
        y = TOP + d["weekday"] * (CELL + GAP)
        lv = level(d["contributionCount"])
        hi = "#e6f6ff" if lv else "#2f5f9e"
        cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{LEVELS[lv]}">'
                     f'<animate attributeName="fill" values="{LEVELS[lv]};{LEVELS[lv]};{hi};{LEVELS[lv]};{LEVELS[lv]}" '
                     f'keyTimes="0;{k0:.3f};{pt:.3f};{k2:.3f};1" dur="{DUR}s" repeatCount="indefinite"/></rect>')
cells = "".join(cells)

random.seed(3)
bubbles = "".join(
    f'<circle cx="{random.randint(PADX, W - PADX)}" cy="{H}" r="{random.choice([2,3,3,4,5])}" fill="none" stroke="#a9d6e5" stroke-opacity=".55" stroke-width="1.2">'
    f'<animate attributeName="cy" from="{H+10}" to="-10" dur="{random.randint(6,11)}s" begin="-{random.randint(0,10)}s" repeatCount="indefinite"/></circle>'
    for _ in range(18))

whale = '''
<g id="whale">
  <g class="spout" opacity="0">
    <path d="M58 -6 C54 -22 46 -26 40 -24 M58 -6 C58 -24 60 -30 66 -32 M58 -6 C64 -20 72 -24 78 -22" stroke="#a9d6e5" stroke-width="3" fill="none" stroke-linecap="round"/>
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.3;.38;.5;1" dur="4s" repeatCount="indefinite"/>
  </g>
  <path d="M10 30 C10 8 34 -2 62 -2 C92 -2 116 10 124 26 C130 22 138 12 150 6 C148 18 146 24 150 32 C140 32 132 32 126 36 C118 50 96 58 66 58 C32 58 10 48 10 30 Z" fill="#3d6fb0"/>
  <path d="M14 38 C26 54 50 58 70 57 C92 56 110 50 120 40 C104 46 84 48 66 48 C44 48 26 44 14 38 Z" fill="#d6e9f7"/>
  <path d="M30 46 C46 51 70 52 92 48 M34 51 C50 55 70 55 86 53" stroke="#9fc0de" stroke-width="1.6" fill="none"/>
  <path d="M62 44 C66 56 76 64 88 64 C80 58 76 52 76 44 Z" fill="#2f5d9a"/>
  <circle cx="30" cy="26" r="3.4" fill="#0b1730"/><circle cx="31.2" cy="24.8" r="1.1" fill="#fff"/>
  <path d="M22 34 C26 37 31 37 34 35" stroke="#0b1730" stroke-width="1.8" fill="none" stroke-linecap="round"/>
  <ellipse cx="44" cy="30" rx="4" ry="2.4" fill="#f2a7b8" opacity=".55"/>
</g>'''

path_y = TOP + 3 * (CELL + GAP) - 20
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1a38"/><stop offset="1" stop-color="#081226"/></linearGradient>
  <radialGradient id="light" cx=".8" cy="0" r=".9"><stop offset="0" stop-color="#3d7fb8" stop-opacity=".35"/><stop offset="1" stop-color="#3d7fb8" stop-opacity="0"/></radialGradient>
  <clipPath id="box"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<g clip-path="url(#box)">
  <rect width="{W}" height="{H}" fill="url(#sea)"/>
  <rect width="{W}" height="{H}" fill="url(#light)"/>
  <text x="{PADX}" y="40" font-family="'Segoe UI',Inter,Helvetica,Arial,sans-serif" font-size="17" font-weight="700" fill="#eef3fa">{total} contribuições no último ano</text>
  <text x="{W-PADX}" y="40" text-anchor="end" font-family="'Segoe UI',Inter,Helvetica,Arial,sans-serif" font-size="13" font-weight="600" fill="#9ec5ea">uma baleia passa por aqui todo dia</text>
  {cells}
  {bubbles}
  <g>
    <animateTransform attributeName="transform" type="translate" values="-170 {path_y};{W+20} {path_y}" dur="{DUR}s" repeatCount="indefinite"/>
    <g><animateTransform attributeName="transform" type="translate" values="0 0;0 -8;0 0;0 8;0 0" dur="2.6s" repeatCount="indefinite"/>
    <g transform="translate(150 0) scale(-1 1)">{whale}</g></g>
  </g>
  <g font-family="'Segoe UI',Inter,Helvetica,Arial,sans-serif" font-size="11" fill="#9db0cc">
    <text x="{W-PADX-150}" y="{H-20}" text-anchor="end">menos</text>
    {''.join(f'<rect x="{W-PADX-142+i*16}" y="{H-30}" width="12" height="12" rx="3" fill="{c}"/>' for i,c in enumerate(LEVELS))}
    <text x="{W-PADX}" y="{H-20}" text-anchor="end">mais</text>
  </g>
</g>
</svg>'''
os.makedirs(OUT, exist_ok=True)
open(os.path.join(OUT, "whale-contributions.svg"), "w").write(svg)
print("ok", total, "contribuições")
