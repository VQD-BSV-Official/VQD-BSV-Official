# Sửa số liệu ở đây rồi chạy lại
L = [("TypeScript",31,"#8b5cf6","#6366f1"),("JavaScript",19,"#fbbf24","#f59e0b"),("Python",19,"#22d3ee","#0ea5e9"),
     ("Jupyter Notebook",12,"#fb7185","#f43f5e"),("HTML",9,"#34d399","#10b981"),("Other",10,"#64748b","#475569")]
import os, json, urllib.request
OWNER = os.environ.get("OWNER")
def api(url):
    h = {"User-Agent": "lang-stats"}
    if os.environ.get("GITHUB_TOKEN"): h["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.load(r)
if OWNER:
    size, page = {}, 1
    while True:
        repos = api(f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}")
        for r in repos:
            if not r["fork"]:
                for k, v in api(r["languages_url"]).items(): size[k] = size.get(k, 0) + v
        if len(repos) < 100: break
        page += 1
    if not size: raise SystemExit("Không tìm thấy dữ liệu ngôn ngữ")
    rank = sorted(size.items(), key=lambda x: -x[1])
    data = rank[:5] + ([("Other", sum(v for _, v in rank[5:]))] if rank[5:] else [])
    total = sum(size.values())
    L = [(k.replace("&","&amp;"), round(v*100/total), L[i][2], L[i][3]) for i, (k, v) in enumerate(data)]
import math
CX, CY, R, N = 360, 220, 96, len(L)
o = ["""<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 40 720 360">
<style>text{font-family:'Segoe UI',Ubuntu,Helvetica,sans-serif;fill:#f8fafc}</style>
<rect x=".5" y="40.5" width="719" height="359" rx="24" fill="#0b1120" stroke="#1e293b"/>
"""]
total, at, seg = sum(x[1] for x in L), 0, []
for i,(n,p,a,b) in enumerate(L):
    v = p*100/total
    ang = (at + v/2)/100*2*math.pi - math.pi/2
    o.append(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="none" stroke="{a}" stroke-width="34" pathLength="100" stroke-dasharray="{max(v-.6,0):.2f} {100-max(v-.6,0):.2f}" stroke-dashoffset="{-at:.2f}" transform="rotate(-90 {CX} {CY})"/>')
    seg.append((i, ang, n, p, a))
    at += v
# chia hai bên, giãn nhãn để không chồng lên nhau
for side in (1, -1):
    g = sorted([x for x in seg if (math.cos(x[1]) >= 0) == (side == 1)], key=lambda x: math.sin(x[1]))
    ys = []
    for x in g:
        y = CY + 138*math.sin(x[1])
        ys.append(max(y, ys[-1]+54) if ys else max(y, 82))
    over = ys[-1]-360 if ys else 0
    if over > 0: ys = [y-over for y in ys]
    for (i,ang,n,p,a), y in zip(g, ys):
        x1, y1 = CX+(R+20)*math.cos(ang), CY+(R+20)*math.sin(ang)
        x2, x3 = CX+side*146, CX+side*176
        anchor = "start" if side == 1 else "end"
        o.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2} {y:.1f}H{x3}" fill="none" stroke="{a}" stroke-width="1.5"/><circle cx="{x1:.1f}" cy="{y1:.1f}" r="3.5" fill="{a}"/>')
        o.append(f'<text x="{x3+side*8}" y="{y:.1f}" text-anchor="{anchor}" style="font-size:17px;font-weight:700">{n}</text><text x="{x3+side*8}" y="{y+23:.1f}" text-anchor="{anchor}" style="font-size:21px;font-weight:800;fill:{a}">{p}%</text>')
o.append(f'<text x="{CX}" y="{CY}" text-anchor="middle" style="font-size:42px;font-weight:800">{L[0][1]}%</text><text x="{CX}" y="{CY+28}" text-anchor="middle" style="font-size:15px;font-weight:700;fill:#e2e8f0">{L[0][0]}</text></svg>')
open("languages-donut.svg","w",encoding="utf-8").write("\n".join(o))
