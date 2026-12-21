# Sửa số liệu ở đây rồi chạy lại
L = [("Rust",72),("Python",14),("Lua",4),("Shell",3),("C",2.5),("Dockerfile",1.5),("Makefile",.6),("Nix",.3),("Vim Script",.1)]

import os, json, urllib.request
OWNER = os.environ.get("OWNER")
MAXN = 9  # số ngôn ngữ tối đa hiển thị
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
    data = rank[:MAXN]
    total = sum(size.values())
    L = [(k.replace("&","&amp;"), v*100/total) for k, v in data]
import math, random
cw = lambda t: sum(4 if c in " il.1tfj,:'" else 11.5 if c in "mwMW%" else 7.8 for c in t)  # ước lượng độ rộng chữ 14px đậm
PULSE = '<animate attributeName="opacity" values=".1;.35;.1" dur="2s" repeatCount="indefinite"/>'
fmt = lambda v: "&lt;0.1" if v < .1 else f"{v:.1f}".rstrip("0").rstrip(".")
random.seed(5)
COLORS = {"Rust":("#ffc48a","#e8482b"),"Python":("#8be9ff","#2563eb"),"Lua":("#d8ccff","#7c3aed"),
          "TypeScript":("#9bdcff","#1d4ed8"),"JavaScript":("#fff0a0","#d97706"),"Other":("#e2e8f0","#475569")}
import zlib
import colorsys
hx = lambda h, l, sa: "#%02x%02x%02x" % tuple(round(c*255) for c in colorsys.hls_to_rgb(h/360, l, sa))  # hex để mọi trình render đều hiểu
hsl = lambda n: (lambda h: (hx(h, .82, .9), hx(h, .42, .7)))(zlib.crc32(n.encode())*137 % 360)
col = [COLORS.get(n) or hsl(n) for i,(n,p) in enumerate(L)]
OUT = os.environ.get("OUT", "languages-donut.svg")
PL = ["jupiter","saturn","uranus","neptune","earth","venus","mars","mercury"]  # xếp theo kích thước thật, giảm dần
PC = {"jupiter":("#f1dcb5","#b37a49"),"saturn":("#f3e2b0","#c29a57"),"uranus":("#c9f6f7","#4fb0c2"),"neptune":("#7fb0ff","#2438c0"),
      "earth":("#6dbcff","#1646a8"),"venus":("#fff1c8","#d49a3a"),"mars":("#f59a6a","#9c3516"),"mercury":("#d6d2cc","#6a6560")}
ORD = ["mercury","venus","earth","mars","jupiter","saturn","uranus","neptune"]  # thứ tự từ Mặt Trời ra
RAD = dict(zip(ORD, (2440,6052,6371,3390,69911,58232,25362,24622)))  # bán kính thật (km)
def ball(i, r):
    k = PL[(i-1) % 8]; a, b = PC[k]; R = random.Random(i); f = lambda v: f"{v:.1f}"
    back = front = extra = ""
    def bnd(cols, n, op):  # dải ngang
        return "".join(f'<rect x="{f(-r)}" y="{f(y)}" width="{f(2*r)}" height="{f(R.uniform(.08,.2)*r)}" fill="{R.choice(cols)}" opacity="{op}"/>' for y in sorted(R.uniform(-r, r) for _ in range(n)))
    def blob(cols, n, rx, ry, op, spread=.7):  # mảng elip xoay ngẫu nhiên
        o = ""
        for _ in range(n):
            t, d = R.uniform(0, 6.28), R.uniform(0, spread)*r; x, y = d*math.cos(t), d*math.sin(t)
            o += f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(R.uniform(*rx)*r)}" ry="{f(R.uniform(*ry)*r)}" transform="rotate({R.randint(0,180)} {f(x)} {f(y)})" fill="{R.choice(cols)}" opacity="{op}"/>'
        return o
    def ring(rx, w, col, op, rot):  # nửa sau vẽ dưới quả cầu, nửa trước vẽ đè lên
        nonlocal back, front
        ry = rx*.27; st = f'fill="none" stroke="{col}" stroke-width="{f(w)}" transform="rotate({rot})"'
        back += f'<ellipse rx="{f(rx)}" ry="{f(ry)}" {st} opacity="{op*.6:.2f}"/>'
        front += f'<path d="M{f(-rx)} 0A{f(rx)} {f(ry)} 0 0 0 {f(rx)} 0" {st} opacity="{op}"/>'
    cap = lambda y: f'<ellipse cy="{f(y*r)}" rx="{f(r*.45)}" ry="{f(r*.18)}" fill="#fff" opacity=".85"/>'
    if k == "jupiter":
        d = bnd(["#a5673c","#f7ead0","#c68b59","#8a4f2b"], 9, .45) + f'<ellipse cx="{f(r*.2)}" cy="{f(r*.32)}" rx="{f(r*.24)}" ry="{f(r*.12)}" fill="#c4492f" opacity=".85"/>'
    elif k == "saturn":
        d = bnd(["#d8bb7c","#fff1c6","#b58f4e"], 6, .35); ring(r*1.75, r*.28, "#cdb27a", .9, -20); ring(r*2.15, r*.12, "#ecdcaa", .8, -20)
    elif k == "uranus":
        d = bnd(["#fff","#7fd3dc"], 3, .2); ring(r*1.7, max(1, r*.08), "#d6f3f5", .7, 80)
    elif k == "neptune":
        d = bnd(["#9cc2ff","#1b2aa0","#fff"], 4, .25) + f'<ellipse cx="{f(-r*.2)}" cy="{f(r*.2)}" rx="{f(r*.2)}" ry="{f(r*.1)}" fill="#14207a" opacity=".6"/>'
    elif k == "earth":
        d = blob(["#3f9f57","#7cc063"], 4, (.15,.35), (.1,.22), .95) + cap(-.95) + cap(.95) + blob(["#fff"], 3, (.2,.4), (.05,.09), .55, .8)
        extra = f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="7s" repeatCount="indefinite"/><circle cx="{f(r*1.9)}" r="{f(max(1.8, r*.22))}" fill="#d8dbe2"/></g>'  # Mặt Trăng
    elif k == "venus":
        d = blob(["#fff","#b87820"], 5, (.7,1.1), (.08,.14), .28, .9)
    elif k == "mars":
        d = blob(["#6d2410"], 3, (.15,.3), (.1,.2), .35) + cap(-.95)
    else:
        d = ""
        for _ in range(4 + int(r/4)):
            t, e, z = R.uniform(0, 6.28), R.uniform(0, .7)*r, R.uniform(.12, .3)*r; x, y = e*math.cos(t), e*math.sin(t)
            d += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(z)}" fill="#4a4642" opacity=".35"/><circle cx="{f(x+z*.18)}" cy="{f(y+z*.18)}" r="{f(z*.85)}" fill="{a}" opacity=".35"/>'
    return (back + f'<radialGradient id="q{i}" cx=".35" cy=".3" r=".8"><stop stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'
            f'<clipPath id="k{i}"><circle r="{f(r)}"/></clipPath><circle r="{f(r)}" fill="url(#q{i})"/><g clip-path="url(#k{i})">{d}</g>'
            f'<circle r="{f(r)}" fill="url(#sh)"/><circle r="{f(r)}" fill="url(#sp)" opacity=".6"/>' + front + extra)
CX, CY = 345, 188  # lệch trái/xuống để quỹ đạo ngoài cùng và nhãn không bị cắt
o = ['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="360" viewBox="0 0 720 360">',
"""<style>text{font-family:'Segoe UI',Ubuntu,Helvetica,sans-serif;fill:#f8fafc;font-weight:700}
.s{animation:t 3s ease-in-out infinite}@keyframes t{50%{opacity:.15}}</style>
<radialGradient id="bg" cx=".35" cy=".5" r=".9"><stop stop-color="#1a1440"/><stop offset="1" stop-color="#05070f"/></radialGradient>
<radialGradient id="glow"><stop offset=".25" stop-color="#ff7a45" stop-opacity=".6"/><stop offset="1" stop-color="#ff7a45" stop-opacity="0"/></radialGradient>
<radialGradient id="sh" cx=".3" cy=".3" r=".85"><stop offset=".5" stop-opacity="0"/><stop offset="1" stop-opacity=".6"/></radialGradient>
<radialGradient id="sp" cx=".32" cy=".26" r=".3"><stop stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<rect x="1" y="1" width="718" height="358" rx="24" fill="url(#bg)" stroke="#33407a" stroke-width="1.5"/>"""]
for _ in range(70):
    o.append(f'<circle class="s" style="animation-delay:{random.random()*3:.1f}s" cx="{random.randint(14,706)}" cy="{random.randint(14,346)}" r="{random.choice([.7,1,1.4])}" fill="#fff"/>')
sc = col[0]
o.append('<style>.q{animation:q 1.6s ease-in-out infinite}.q2{animation-delay:-.8s}@keyframes q{50%{transform:rotate(12deg)}}.bob{animation:bob 2.4s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-4px)}}</style>')
o.append(f'<circle cx="{CX}" cy="{CY}" r="74" fill="url(#glow)"><animate attributeName="r" values="70;80;70" dur="4s" repeatCount="indefinite"/></circle><circle cx="{CX}" cy="{CY}" r="50" fill="#140f24" stroke="{sc[0]}" stroke-width="1.5"/>')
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
o.append(f'<text x="{CX}" y="{CY+34}" text-anchor="middle" style="font-size:12px">{L[0][0]} <tspan style="fill:{sc[0]}">{fmt(L[0][1])}%</tspan></text>')
# quỹ đạo theo thứ tự thật; bán kính = căn bậc bốn bán kính thật, Mộc tinh = 22px
pl = {}
N = max(len(L), len(PL) + 1)  # thiếu ngôn ngữ vẫn đủ 8 hành tinh
for i in range(1, N):
    k = PL[(i-1) % 8]; rx = 106 + ORD.index(k)*18; pl[i] = (rx, rx*.62, 22*(RAD[k]/69911)**.25)
def gap(a, b, d):  # khoảng hở nhỏ nhất giữa 2 hành tinh cùng tốc độ góc, lệch pha d
    return min(math.hypot(a[0]*math.cos(u)-b[0]*math.cos(u+d), a[1]*math.sin(u)-b[1]*math.sin(u+d)) for u in (t*math.pi/36 for t in range(72))) - a[2] - b[2]
PH = {}  # pha ban đầu: xếp lần lượt từ quả to nhất, chọn pha làm khoảng hở nhỏ nhất lớn nhất
for i in sorted(pl, key=lambda i: -pl[i][2]):
    PH[i] = max((d*math.pi/36 for d in range(72)), key=lambda d: min([gap(pl[j], pl[i], d-PH[j]) for j in PH] or [0]))
for i in sorted(range(1, N), key=lambda i: i < len(L)):  # hành tinh trống vẽ trước để không che nhãn
    has = i < len(L)
    name, p = L[i] if has else ("", 0); c = col[i][0] if has else PC[PL[(i-1) % 8]][0]
    rx, ry, r = pl[i]; dur = 60  # cùng tốc độ góc nên khoảng cách giữa các hành tinh giữ nguyên, không va nhau
    pts = [f"{CX+rx*math.cos(PH[i]+k*math.pi/36):.1f} {CY+ry*math.sin(PH[i]+k*math.pi/36):.1f}" for k in range(73)]
    o.append(f'<ellipse cx="{CX}" cy="{CY}" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" stroke="{c}" stroke-opacity=".28" stroke-dasharray="3 6"/>')
    o.append(f'<g transform="translate({pts[0]})"><animateTransform attributeName="transform" type="translate" values="{";".join(pts)}" dur="{dur}s" repeatCount="indefinite"/>'
             f'<circle r="{r+5:.1f}" fill="{c}" opacity=".18">{PULSE if has and p<5 else ""}</circle>{ball(i, r)}')
    if has:  # chỉ hành tinh có ngôn ngữ mới có nhãn
        tw = cw(f"{name} {fmt(p)}%".replace("&lt;","<").replace("&amp;","&")); w = tw + 8
        o.append(
             # đường chỉ gấp khúc: nét chéo, gạch chân dưới chữ, chấm ở đuôi
             f'<path d="M0 0L{r+9:.1f} {-r-12:.1f}H{r+9+w:.1f}" fill="none" stroke="{c}" stroke-width="5" stroke-opacity=".18" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="M0 0L{r+9:.1f} {-r-12:.1f}H{r+9+w:.1f}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<circle cx="{r+9+w:.1f}" cy="{-r-12:.1f}" r="3" fill="{c}"/>'
             f'<text x="{r+13:.1f}" y="{-r-18:.1f}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs" style="font-size:14px">{name} <tspan style="fill:{c}">{fmt(p)}%</tspan></text>')
    o.append('</g>')
o.append('</svg>')
open(OUT,"w",encoding="utf-8").write("\n".join(o))
