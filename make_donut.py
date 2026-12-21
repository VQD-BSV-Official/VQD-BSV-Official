# Sửa số liệu ở đây rồi chạy lại
L = [("Rust",72),("Python",23),("Lua",3),("Other",2)]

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
    # ngôn ngữ dưới 2% được gộp vào Other
    data = [x for x in rank[:5] if x[1] >= 0.02*sum(size.values())]
    if rank[len(data):]: data.append(("Other", sum(v for _, v in rank[len(data):])))
    total = sum(size.values())
    L = [(k.replace("&","&amp;"), round(v*100/total)) for k, v in data]
import math, random
random.seed(5)
COLORS = {"Rust":("#ffc48a","#e8482b"),"Python":("#8be9ff","#2563eb"),"Lua":("#d8ccff","#7c3aed"),
          "TypeScript":("#9bdcff","#1d4ed8"),"JavaScript":("#fff0a0","#d97706"),"Other":("#e2e8f0","#475569")}
SPARE = [("#a7f3d0","#059669"),("#fbcfe8","#db2777"),("#fde68a","#ca8a04"),("#c7d2fe","#4f46e5"),("#fecdd3","#be123c")]
col = [COLORS.get(n, SPARE[i % len(SPARE)]) for i,(n,p) in enumerate(L)]
CX, CY = 360, 180
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 0 720 360">',
"""<style>text{font-family:'Segoe UI',Ubuntu,Helvetica,sans-serif;fill:#f8fafc;font-weight:700}
.s{animation:t 3s ease-in-out infinite}@keyframes t{50%{opacity:.15}}</style>
<radialGradient id="bg" cx=".35" cy=".5" r=".9"><stop stop-color="#1a1440"/><stop offset="1" stop-color="#05070f"/></radialGradient>
<radialGradient id="glow"><stop offset=".25" stop-color="#ff7a45" stop-opacity=".6"/><stop offset="1" stop-color="#ff7a45" stop-opacity="0"/></radialGradient>
<rect x="1" y="1" width="718" height="358" rx="24" fill="url(#bg)" stroke="#33407a" stroke-width="1.5"/>"""]
for i,(a,b) in enumerate(col):
    o.append(f'<radialGradient id="p{i}" cx=".35" cy=".3" r=".8"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>')
for _ in range(70):
    o.append(f'<circle class="s" style="animation-delay:{random.random()*3:.1f}s" cx="{random.randint(14,706)}" cy="{random.randint(14,346)}" r="{random.choice([.7,1,1.4])}" fill="#fff"/>')
sc = col[0]
o.append('<style>.q{animation:q 1.6s ease-in-out infinite}.q2{animation-delay:-.8s}@keyframes q{50%{transform:rotate(12deg)}}.bob{animation:bob 2.4s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-4px)}}</style>')
o.append(f'<circle cx="{CX}" cy="{CY}" r="74" fill="url(#glow)"/><circle cx="{CX}" cy="{CY}" r="50" fill="#140f24" stroke="{sc[0]}" stroke-width="1.5"/>')
mark = len(o)
# cua pixel: mỗi ký tự là một ô, hai khung hình thay nhau để càng kẹp
BODY = ["....W.W....W.W....","....WKW....WKW....",".....R......R.....",".....R......R.....",
        "....DRRRRRRRRD....","...DRHHRRRRRRRD...","..DRHRRRRRRRRRRD..","..DRRRRRRRRRRRRD..",
        "...DDRRRRRRRRDD...","..D..DDDDDDDD..D..",".D..D......D..D..."]
OPEN = ["R.R","RHR","RRR",".R."]; SHUT = [".R.","RHR","RRR",".R."]
PAL = {"R":"#ee5a36","D":"#a82a1a","H":"#ffa07a","W":"#ffffff","K":"#140f24"}
def smooth(g):  # thuật toán Scale2x: nhân đôi độ phân giải và làm mềm góc
    g = ["."*(len(g[0])+2)] + ["."+r+"." for r in g] + ["."*(len(g[0])+2)]
    out = []
    for y in range(1, len(g)-1):
        top, bot = "", ""
        for x in range(1, len(g[0])-1):
            P, U, D, Lf, Rt = g[y][x], g[y-1][x], g[y+1][x], g[y][x-1], g[y][x+1]
            top += (Lf if Lf==U and Lf!=D and U!=Rt else P) + (Rt if U==Rt and U!=Lf and Rt!=D else P)
            bot += (Lf if D==Lf and D!=Rt and Lf!=U else P) + (Rt if Rt==D and Rt!=U and D!=Lf else P)
        out += [top, bot]
    return out
def pix(rows, x0, y0):
    rows = smooth(smooth(rows))
    return "".join(f'<rect x="{x0+i}" y="{y0+j}" width="1.05" height="1.05" fill="{PAL[ch]}"/>' for j,row in enumerate(rows) for i,ch in enumerate(row) if ch in PAL)
o.append('<style>.f1{animation:fl 1.2s steps(1) infinite}.f2{animation:fl 1.2s -.6s steps(1) infinite}@keyframes fl{50%{opacity:0}}</style>')
o.append(f'<g transform="translate({CX-36} {CY-34})">{pix(BODY,0,0)}')
for cls, claw in (("f1",OPEN),("f2",SHUT)):
    o.append(f'<g class="{cls}">{pix(claw,-6,8)}{pix(claw,66,8)}<path d="M2 24h4v4h4v4H6v-4H2ZM70 24h-4v4h-4v4h4v-4h4Z" fill="#a82a1a"/></g>')
o.append('</g>')
# nếu repo có file ferris.svg hoặc ferris.png thì dùng nó thay cho cua pixel
import base64
for fn, mime in (("ferris.svg","image/svg+xml"), ("ferris.png","image/png")):
    if os.path.exists(fn):
        with open(fn, "rb") as fh: b64 = base64.b64encode(fh.read()).decode()
        del o[mark:]
        o.append(f'<image class="bob" x="{CX-40}" y="{CY-36}" width="80" height="56" href="data:{mime};base64,{b64}"/>')
        break
o.append(f'<text x="{CX}" y="{CY+34}" text-anchor="middle" style="font-size:12px">{L[0][0]} <tspan style="fill:{sc[0]}">{L[0][1]}%</tspan></text>')
n = len(L)-1
for i in range(1, len(L)):
    name, p = L[i]; c = col[i][0]
    rx = 100 + (i-1)*min(120/max(n-1,1),56); ry = rx*.62
    r = 6 + math.sqrt(p)*2.2; dur = 24+i*10
    pts = [f"{CX+rx*math.cos(i*1.9+k*math.pi/36):.1f} {CY+ry*math.sin(i*1.9+k*math.pi/36):.1f}" for k in range(73)]
    w = len(f"{name} {p}%")*8.4 + 22
    o.append(f'<ellipse cx="{CX}" cy="{CY}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{c}" stroke-opacity=".28" stroke-dasharray="3 6"/>')
    o.append(f'<g transform="translate({pts[0]})"><animateTransform attributeName="transform" type="translate" values="{";".join(pts)}" dur="{dur}s" repeatCount="indefinite"/>'
             f'<circle r="{r+5:.1f}" fill="{c}" opacity=".18"/><circle r="{r:.1f}" fill="url(#p{i})"/>'
             # đường chỉ gấp khúc: chấm neo, nét chéo, gạch chân dưới chữ
             f'<path d="M0 0L{r+9:.1f} {-r-12:.1f}H{r+9+w:.1f}" fill="none" stroke="{c}" stroke-width="5" stroke-opacity=".18" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M0 0L{r+9:.1f} {-r-12:.1f}H{r+9+w:.1f}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<circle r="3" fill="#fff"/><circle cx="{r+9+w:.1f}" cy="{-r-12:.1f}" r="3" fill="{c}"/>'
             f'<text x="{r+13:.1f}" y="{-r-18:.1f}" style="font-size:14px">{name} <tspan style="fill:{c}">{p}%</tspan></text></g>')
o.append('</svg>')
open("languages-donut.svg","w",encoding="utf-8").write("\n".join(o))
