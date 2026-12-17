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
H = TOP + 7 * (CELL + GAP) + 64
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
    pt = min(.97, max(.02, (x - 90 + 220) / (W + 240)))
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
<g id="jubarte">
  <g opacity="0">
    <path d="M44 6 C40 -10 32 -14 26 -12 M44 6 C44 -12 46 -18 52 -20 M44 6 C50 -8 58 -12 64 -10" stroke="#a9d6e5" stroke-width="3" fill="none" stroke-linecap="round"/>
    <animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.3;.38;.52;1" dur="4.5s" repeatCount="indefinite"/>
  </g>
  <path d="M158 30 C170 26 180 16 198 8 C195 18 193 24 204 30 C193 34 189 38 198 48 C182 43 172 36 158 35 Z" fill="#2b4f86"/>
  <path d="M198 8 l3 4 -3 3 M204 30 l-3 2 M198 48 l3 -4" stroke="#1f3d6b" stroke-width="2" fill="none"/>
  <path d="M6 34 C6 18 28 8 62 8 C102 8 136 16 162 28 L162 36 C138 48 102 56 64 56 C28 56 6 50 6 34 Z" fill="#2b4f86"/>
  <path d="M116 15 C122 7 130 7 134 17 Z" fill="#2b4f86"/>
  <path d="M10 40 C26 54 58 58 94 54 C70 51 38 49 10 40 Z" fill="#dbe9f6"/>
  <path d="M16 44 C34 52 60 54 84 53 M22 48 C40 54 60 55 78 55" stroke="#9fbfdc" stroke-width="1.4" fill="none"/>
  <g fill="#1f3d6b"><circle cx="14" cy="26" r="2"/><circle cx="20" cy="21" r="2"/><circle cx="27" cy="17" r="2"/><circle cx="35" cy="14" r="2"/><circle cx="18" cy="30" r="1.6"/><circle cx="25" cy="25" r="1.6"/><circle cx="32" cy="21" r="1.6"/></g>
  <path d="M50 44 C62 62 86 80 116 88 C124 90 125 84 118 81 C96 72 76 58 66 44 Z" fill="#e8f1fa"/>
  <path d="M70 62 l-3 3 M84 72 l-3 3 M98 79 l-2 3" stroke="#b9d2ea" stroke-width="2"/>
  <circle cx="34" cy="33" r="3.2" fill="#0b1730"/><circle cx="35.1" cy="31.9" r="1" fill="#fff"/>
  <path d="M8 38 C16 42 26 42 34 39" stroke="#0b1730" stroke-width="1.6" fill="none" stroke-linecap="round"/>
  <ellipse cx="46" cy="38" rx="4" ry="2.2" fill="#f2a7b8" opacity=".5"/>
</g>'''

path_y = TOP + 2 * (CELL + GAP) - 22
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
  <text x="{W-PADX}" y="40" text-anchor="end" font-family="'Segoe UI',Inter,Helvetica,Arial,sans-serif" font-size="13" font-weight="600" fill="#9ec5ea">uma jubarte passa por aqui todo dia</text>
  {cells}
  {bubbles}
  <g>
    <animateTransform attributeName="transform" type="translate" values="-220 {path_y};{W+20} {path_y}" dur="{DUR}s" repeatCount="indefinite"/>
    <g><animateTransform attributeName="transform" type="translate" values="0 0;0 -8;0 0;0 8;0 0" dur="2.6s" repeatCount="indefinite"/>
    <g transform="translate(205 0) scale(-1 1)">{whale}</g></g>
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
