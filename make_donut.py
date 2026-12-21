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
    stars = forks = 0
    while True:
        repos = api(f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}")
        for r in repos:
            if not r["fork"]:
                stars += r["stargazers_count"]; forks += r["forks_count"]
                for k, v in api(r["languages_url"]).items(): size[k] = size.get(k, 0) + v
        if len(repos) < 100: break
        page += 1
    if not size: raise SystemExit("Không tìm thấy dữ liệu ngôn ngữ")
    rank = sorted(size.items(), key=lambda x: -x[1])
    data = rank[:MAXN]
    total = sum(size.values())
    L = [(k.replace("&","&amp;"), v*100/total) for k, v in data]
# ---- dữ liệu cho 2 bảng bên ----
import datetime as dt, html, random
now = dt.datetime.now(dt.timezone.utc)
def gql(query, **v):
    body = json.dumps({"query": query, "variables": v}).encode()
    h = {"User-Agent": "lang-stats", "Authorization": "Bearer " + os.environ["GITHUB_TOKEN"]}
    with urllib.request.urlopen(urllib.request.Request("https://api.github.com/graphql", data=body, headers=h), timeout=30) as r:
        j = json.load(r)
    if j.get("errors") or not j["data"]["user"]: raise SystemExit(f"GraphQL lỗi: {j.get('errors') or 'không tìm thấy user'}")
    return j["data"]["user"]
def streaks(counts):  # (chuỗi hiện tại, chuỗi dài nhất); hôm nay chưa commit thì chưa tính là đứt
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0; best = max(best, run)
    cur = 0
    for c in reversed(counts if not counts or counts[-1] else counts[:-1]):
        if not c: break
        cur += 1
    return cur, best
def ago(iso):
    t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    sec = max(0, (now - t).total_seconds())
    if sec < 3600: return f"{int(sec//60)}m ago"
    if sec < 86400: return f"{int(sec//3600)}h ago"
    d = int(sec // 86400)
    return "yesterday" if d == 1 else f"{d}d ago"

WEEKS = 22
commits, days, latest = None, [], []  # None / rỗng = chưa có dữ liệu
cur = best = prs = closed = None
if not OWNER:  # số liệu mẫu để xem thử
    rd = random.Random(7)
    commits, cur, best, stars, forks, prs, closed = 1248, 17, 31, 342, 58, 96, 41
    days = [(w, d, rd.choice([0,0,1,3,6,9])) for w in range(WEEKS) for d in range(7)]
    latest = [("feat: always show 8 planets","2h ago"),("fix: hidden labels","yesterday"),
              ("style: snapping crab claws","3d ago"),("docs: update README","5d ago")]
elif os.environ.get("GITHUB_TOKEN"):
    u = gql("""query($o:String!){user(login:$o){id
      pullRequests{totalCount} issues(states:CLOSED){totalCount}
      contributionsCollection{totalCommitContributions contributionCalendar{weeks{contributionDays{weekday contributionCount}}}}}}""", o=OWNER)
    cc = u["contributionsCollection"]; weeks = cc["contributionCalendar"]["weeks"]
    commits, prs, closed = cc["totalCommitContributions"], u["pullRequests"]["totalCount"], u["issues"]["totalCount"]
    cur, best = streaks([d["contributionCount"] for w in weeks for d in w["contributionDays"]])
    days = [(x, d["weekday"], d["contributionCount"]) for x, w in enumerate(weeks[-WEEKS:]) for d in w["contributionDays"]]
    # chỉ lấy repo công khai để không lộ nội dung commit của repo riêng tư
    rs = gql("""query($o:String!,$id:ID!){user(login:$o){repositories(first:20,privacy:PUBLIC,ownerAffiliations:OWNER,isFork:false,orderBy:{field:PUSHED_AT,direction:DESC}){
      nodes{defaultBranchRef{target{... on Commit{history(first:4,author:{id:$id}){nodes{messageHeadline committedDate}}}}}}}}}""", o=OWNER, id=u["id"])
    found = [c for r in rs["repositories"]["nodes"] if r["defaultBranchRef"] for c in r["defaultBranchRef"]["target"]["history"]["nodes"]]
    found.sort(key=lambda c: c["committedDate"], reverse=True)
    latest = [(c["messageHeadline"], ago(c["committedDate"])) for c in found[:4]]
else:
    print("Thiếu GITHUB_TOKEN: bỏ trống commit log, streak, PR và issue")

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
SHIFT = 285  # dời hệ mặt trời sang phải, chừa chỗ cho bảng Commit log
o = ['',  # thẻ <svg> và nền: điền ở cuối, khi đã biết chiều rộng
"""<style>text{font-family:'Segoe UI',Ubuntu,Helvetica,sans-serif;fill:#f8fafc;font-weight:700}
.s{animation:t 3s ease-in-out infinite}@keyframes t{50%{opacity:.15}}</style>
<radialGradient id="bg" cx=".35" cy=".5" r=".9"><stop stop-color="#1a1440"/><stop offset="1" stop-color="#05070f"/></radialGradient>
<radialGradient id="glow"><stop offset=".25" stop-color="#ff7a45" stop-opacity=".6"/><stop offset="1" stop-color="#ff7a45" stop-opacity="0"/></radialGradient>
<radialGradient id="sh" cx=".3" cy=".3" r=".85"><stop offset=".5" stop-opacity="0"/><stop offset="1" stop-opacity=".6"/></radialGradient>
<radialGradient id="sp" cx=".32" cy=".26" r=".3"><stop stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>""",
'']
stars_at = len(o); o.append('')  # sao nền, điền ở cuối
o.append(f'<g transform="translate({SHIFT} 0)">')
right = CX + 252  # mép phải xa nhất của hành tinh và nhãn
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
    reach = r*2.2
    if has: reach = max(reach, r + 12 + w)
    right = max(right, CX + rx + reach)
    o.append('</g>')
o.append('</g>')

# ---- bảng trái: Commit log ----
def txt(x, y, t, size=12, extra="", anchor=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}"{a} style="font-size:{size}px;{extra}">{t}</text>'
MUTED = "fill:#94a3b8"
def clean(t, limit=205):  # cắt ngắn, bỏ ký tự điều khiển, thoát ký tự XML
    t = "".join(c for c in t if c.isprintable())
    if cw(t)*12/14 > limit:
        while t and cw(t + "...")*12/14 > limit: t = t[:-1]
        t = t.rstrip() + "..."
    return html.escape(t)
num = lambda v: "–" if v is None else f"{v:,}"
o.append('<style>.wv{animation:wv 4s ease-in-out infinite}@keyframes wv{8%{filter:brightness(1.9)}16%{filter:brightness(1)}}</style>')
note = "demo data" if not OWNER else ("needs GITHUB_TOKEN" if commits is None else "past year")
o.append(txt(28, 36, "Commit log", 16) + txt(28, 56, f"{num(commits)} commits ({note})", 11, MUTED))
top = max([c for _,_,c in days] or [0]) or 1
cells = {(x, y): c for x, y, c in days}
last = max([x for x,_,_ in days] or [WEEKS-1])
for x in range(WEEKS):
    for y in range(7):
        if days and x == last and (x, y) not in cells: continue  # ngày chưa tới
        c = cells.get((x, y), 0); q = c/top
        lv = 0 if not c else 1 if q <= .25 else 2 if q <= .5 else 3 if q <= .8 else 4
        anim = 'class="s"' if lv == 4 else f'class="wv" style="animation-delay:{x*.09:.2f}s"'
        o.append(f'<rect {anim} x="{28+x*14}" y="{72+y*14}" width="11" height="11" rx="3" fill="{["#1b2145","#4a2c55","#8c3a4a","#e8482b","#ffc48a"][lv]}"/>')
o.append(txt(28, 200, "Latest"))
if not latest: o.append(txt(28, 224, "No public commits to show", 11, MUTED))
else:
    end = 220 + 34*(len(latest)-1)
    if len(latest) > 1: o.append(f'<path d="M34 220V{end}" stroke="#33407a" stroke-width="2"/>')
    for i, (msg, when) in enumerate(latest):
        y = 220 + 34*i; pulse = '<animate attributeName="r" values="5;9;5" dur="2s" repeatCount="indefinite"/>' if i == 0 else ""
        o.append(f'<circle cx="34" cy="{y}" r="5" fill="{["#ffc48a","#8be9ff","#d8ccff","#e2e8f0"][i]}">{pulse}</circle>'
                 + txt(50, y+4, clean(msg)) + txt(330, y+4, when, 11, MUTED, "end"))
    if len(latest) > 1: o.append(f'<circle r="3" fill="#fff"><animateMotion path="M34 {end}V220" dur="3s" repeatCount="indefinite"/></circle>')

# ---- bảng phải: Achievements ----
split = round(SHIFT + right + 17)  # vạch chia tự dời theo nhãn dài nhất
W = split + 180
for x in (360, split): o.append(f'<path d="M{x} 24V336" stroke="#33407a" stroke-dasharray="3 6"/>')
o.append(f'<g transform="translate({split-360} 0)">')
o.append(txt(374, 36, "Achievements", 16) + txt(374, 56, f"Longest streak: {num(best)}{'' if best is None else ' days'}", 11, "font-weight:400;"+MUTED))
o.append('<circle cx="450" cy="140" r="70" fill="url(#glow)"><animate attributeName="r" values="66;74;66" dur="2s" repeatCount="indefinite"/></circle>')
A = "M0 0C-30 0-48-20-46-46C-44-68-28-76-24-94C-14-86-12-76-12-68C-4-82-10-104 6-122C8-98 24-88 36-72C44-62 48-52 46-40C44-16 28 0 0 0Z"
B = "M0 0C-30 0-47-20-45-46C-43-66-34-78-32-98C-20-88-15-76-13-66C-2-84-4-102-4-118C10-98 26-90 34-74C45-62 49-52 46-40C44-16 28 0 0 0Z"
for scale, fill, d1, d2, dur in ((1,"#e8482b",A,B,1.3),(.78,"#ff8a3c",B,A,1),(.54,"#ffc45e",A,B,.8)):
    o.append(f'<g transform="translate(450 188) scale({scale})"><path fill="{fill}" d="{d1}"><animate attributeName="d" values="{d1};{d2};{d1}" dur="{dur}s" repeatCount="indefinite"/></path></g>')
for x, y, r, d, b in ((405,130,2,1.8,0),(488,140,1.6,2.2,.6),(430,95,1.4,2,1.1),(470,100,1.8,2.4,1.5)):  # tia lửa
    o.append(f'<circle cx="{x}" r="{r}" fill="#ffd85e" opacity="0"><animate attributeName="cy" values="{y};{y-55}" dur="{d}s" begin="{b}s" repeatCount="indefinite"/>'
             f'<animate attributeName="opacity" values="0;.9;0" dur="{d}s" begin="{b}s" repeatCount="indefinite"/></circle>')
o.append(txt(450, 176, num(cur), 30, "fill:#4a1406", "middle") + txt(450, 201, "day streak", 10, "font-weight:400;fill:#ffc48a", "middle"))
ICON = ('<path d="M0-8L2.2-2.8L7.8-2.4L3.5 1.3L4.9 6.8L0 3.8L-4.9 6.8L-3.5 1.3L-7.8-2.4L-2.2-2.8Z"/>',
        '<circle cx="-4.5" cy="-5" r="2"/><circle cx="4.5" cy="-5" r="2"/><circle cy="6" r="2"/><path d="M-4.5-3Q-4.5 1 0 1Q4.5 1 4.5-3M0 1V4"/>',
        '<circle cx="-4.5" cy="-5" r="2"/><circle cx="-4.5" cy="5" r="2"/><circle cx="4.5" cy="5" r="2"/><path d="M-4.5-3V3M4.5 3V-2Q4.5-5 0-5M2-7.5L-.5-5L2-2.5"/>',
        '<circle r="7.5"/><path d="M-3.2 0L-1 2.3L3.4-2.3"/>')
rows = (("Stars", stars, "#ffd85e"), ("Forks", forks, "#8be9ff"), ("Pull requests", prs, "#d8ccff"), ("Closed issues", closed, "#7cc063"))
for i, (label, val, color) in enumerate(rows):
    y = 224 + 34*i
    if i: o.append(f'<path d="M394 {y-21}H526" stroke="#fff" stroke-opacity=".07"/>')
    o.append(f'<g transform="translate(380 {y-4})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICON[i]}</g>'
             + txt(394, y, label, 12, "font-weight:400;fill:#cbd5e1") + txt(526, y, num(val), 14, "fill:"+color, "end"))
o.append('</g>')

o[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="360" viewBox="0 0 {W} 360">'
o[2] = f'<rect x="1" y="1" width="{W-2}" height="358" rx="24" fill="url(#bg)" stroke="#33407a" stroke-width="1.5"/>'
o[stars_at] = "".join(f'<circle class="s" style="animation-delay:{random.random()*3:.1f}s" cx="{random.randint(14,W-14)}" cy="{random.randint(14,346)}" r="{random.choice([.7,1,1.4])}" fill="#fff"/>' for _ in range(110))
o.append('</svg>')
open(OUT,"w",encoding="utf-8").write("\n".join(o))
