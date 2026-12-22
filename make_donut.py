# Sửa số liệu ở đây rồi chạy lại
# Thẻ social: (tên, chữ hiển thị trên thẻ). Bỏ dòng nào thì mất thẻ đó. Tên hợp lệ: YouTube Facebook Telegram WhatsApp Gmail PayPal
SOCIAL = [("YouTube","@QuangDai.DataRecovery"),
          ("Facebook","fb.com/61596251660947"),
          # ("Telegram","@ten_telegram"),   # bỏ dấu # và điền tên thật để bật
          # ("WhatsApp","+84 xxx xxx xxx"),
          ("Gmail","QDai.Dev08@gmail.com"),
          ("PayPal","paypal.me/QDaiDev08")]
L = [("Rust",72),("Python",14),("Lua",4),("Shell",3),("C",2.5),("Dockerfile",1.5),("Makefile",.6),("Nix",.3),("Vim Script",.1)]

import os, json, urllib.request, functools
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
    if sec < 3600: return f"{int(sec//60)}m"
    if sec < 86400: return f"{int(sec//3600)}h"
    return f"{int(sec//86400)}d"

WEEKS = 22
commits, days, latest = None, [], []  # None / rỗng = chưa có dữ liệu
cur = best = prs = closed = None
if not OWNER:  # số liệu mẫu để xem thử
    rd = random.Random(7)
    commits, cur, best, stars, forks, prs, closed = 1248, 17, 31, 342, 58, 96, 41
    days = [(w, d, rd.choice([0,0,1,3,6,9])) for w in range(WEEKS) for d in range(7)]
    latest = [("feat: always show 8 planets","2h"),("fix: hidden labels","1d"),
              ("style: snapping crab claws","3d"),("docs: update README","5d")]
elif os.environ.get("GITHUB_TOKEN"):
    u = gql("""query($o:String!){user(login:$o){id
      pullRequests{totalCount} issues(states:CLOSED){totalCount}
      contributionsCollection{contributionYears contributionCalendar{weeks{contributionDays{weekday contributionCount}}}}}}""", o=OWNER)
    cc = u["contributionsCollection"]; weeks = cc["contributionCalendar"]["weeks"]
    prs, closed = u["pullRequests"]["totalCount"], u["issues"]["totalCount"]
    commits, daily = 0, {}
    for year in sorted(cc["contributionYears"]):  # API chỉ cho hỏi tối đa 1 năm mỗi lần
        yc = gql("""query($o:String!,$a:DateTime!,$b:DateTime!){user(login:$o){contributionsCollection(from:$a,to:$b){
          totalCommitContributions contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}""",
          o=OWNER, a=f"{year}-01-01T00:00:00Z", b=min(f"{year}-12-31T23:59:59Z", now.strftime("%Y-%m-%dT%H:%M:%SZ")))["contributionsCollection"]
        commits += yc["totalCommitContributions"]
        daily.update({d["date"]: d["contributionCount"] for w in yc["contributionCalendar"]["weeks"] for d in w["contributionDays"]})
    cur, best = streaks([daily[k] for k in sorted(daily)])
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
CX, CY = 370, 210
W, H = 980, 645
SHIFT = 120  # đưa hệ mặt trời vào giữa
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
    k = PL[(i-1) % 8]; j = ORD.index(k); rx = 120 + j*40; pl[i] = (rx, 72 + j*14, 22*(RAD[k]/69911)**.25)
# chọn pha quỹ đạo + góc đặt nhãn (sx, sy) sao cho hành tinh và nhãn không đè nhau suốt vòng quay (dò từng quả, có khởi động lại)
lw = {i: cw(f"{L[i][0]} {fmt(L[i][1])}%".replace("&lt;","<").replace("&amp;","&")) + 8 for i in pl if i < len(L)}
EXT = {"saturn": 2.15, "earth": 2.1, "uranus": 1.5}  # vành đai, Mặt Trăng
TS = [k*math.pi/36 for k in range(0, 72, 2)]
CORE = (CX-52, CY-52, CX+52, CY+52)
@functools.lru_cache(None)
def shape(i, ph, d):  # mỗi khung: (hộp hành tinh, hộp nhãn) và điểm phạt riêng
    rx, ry, r = pl[i]; e = r*EXT.get(PL[(i-1) % 8], 1); out = []; pen = 0
    for t in TS:
        x, y = CX+rx*math.cos(ph*math.pi/36+t), CY+ry*math.sin(ph*math.pi/36+t)
        boxes = [(x-e, y-e, x+e, y+e)]
        if d:
            x0 = x+r+9 if d[0] > 0 else x-r-9-lw[i]; y0 = y-r-31 if d[1] < 0 else y+r+2
            boxes.append((x0, y0, x0+lw[i]+3, y0+22))
        for b in boxes:
            pen += area(b, CORE) + 20*(max(0, -SHIFT-b[0]) + max(0, b[2]-W+SHIFT) + max(0, -b[1]) + max(0, b[3]-415))
        out.append(boxes)
    return out, pen
def area(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return (w+3)*(h+3) + 20 if w > -3 and h > -3 else 0
def cost(i, st, placed, lim=math.inf):
    a, pen = shape(i, *st)
    for j, sj in placed.items():
        if j != i:
            pen += sum(area(p, q) for u, v in zip(a, shape(j, *sj)[0]) for p in u for q in v)
            if pen >= lim: break
    return pen
def solve(seed):
    rd = random.Random(seed); st = {}
    order = sorted(pl, key=lambda i: -(lw.get(i, 0) + 4*pl[i][2]))
    if seed: rd.shuffle(order)
    for _ in range(6):
        moved = False
        for i in order:
            opts = [(ph, d) for ph in range(72) for d in (((1,-1), (1,1), (-1,-1), (-1,1)) if i in lw else (None,))]
            lim = cost(i, st[i], st) if i in st else math.inf
            for o in opts:
                c = cost(i, o, st, lim)
                if c < lim: lim = c; st[i] = o; moved = True
        total = sum(cost(i, st[i], st) for i in st)
        if not total or not moved: break
    return total, st
sol = (math.inf, None)
for seed in range(8):
    sol = min(sol, solve(seed), key=lambda x: x[0])
    if not sol[0]: break
PH = {i: v[0]*math.pi/36 for i, v in sol[1].items()}
DIR = {i: v[1] for i, v in sol[1].items() if v[1]}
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
        sx, sy = DIR[i]; ly = sy * (r+12 if sy < 0 else r+22); ex = sx*(r+9+w)
        k = (r+5) / math.hypot(r+9, ly)  # đầu đường chỉ dừng cách mép hành tinh 5px
        d = f"M{sx*k*(r+9):.1f} {k*ly:.1f}L{sx*(r+9):.1f} {ly:.1f}H{ex:.1f}"
        o.append(
             # đường chỉ gấp khúc: nét chéo, gạch chân dưới chữ, chấm ở đuôi
             f'<path d="{d}" fill="none" stroke="{c}" stroke-width="5" stroke-opacity=".18" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
             f'<circle cx="{ex:.1f}" cy="{ly:.1f}" r="3" fill="{c}"/>'
             f'<text x="{r+13 if sx > 0 else ex+4:.1f}" y="{ly-6:.1f}" textLength="{tw:.1f}" lengthAdjust="spacingAndGlyphs" style="font-size:14px">{name} <tspan style="fill:{c}">{fmt(p)}%</tspan></text>')
    o.append('</g>')
o.append('</g>')

# ---- phần dưới: commit, commit mới nhất, chuỗi ngày ----
def T(x, y, t, size=13, fill="#f8fafc", weight=700, end=False):
    a = ' text-anchor="end"' if end else ""
    return f'<text x="{x}" y="{y}"{a} style="font-size:{size}px;font-weight:{weight};fill:{fill}">{t}</text>'
MUTED = "#a5b4cc"
def clean(t, limit=215):  # cắt ngắn, bỏ ký tự điều khiển, thoát ký tự XML
    t = "".join(c for c in t if c.isprintable())
    if cw(t)*13/14 > limit:
        while t and cw(t + "...")*13/14 > limit: t = t[:-1]
        t = t.rstrip() + "..."
    return html.escape(t)
num = lambda v: "–" if v is None else f"{v:,}"
note = " (demo data)" if not OWNER else (" (needs GITHUB_TOKEN)" if commits is None else "")
o.append(f'<path d="M32 415H{W-32}M362 439V613M690 439V613" fill="none" stroke="#33407a" stroke-dasharray="3 6"/>')
o.append('<g transform="translate(0 425)">')
# cột 1: tổng commit và lưới 22 tuần
o.append(T(32, 36, f"{num(commits)} commits", 18) + T(32, 58, "All time" + note, 13, MUTED, 400))
top = max([c for _,_,c in days] or [0]) or 1
cells = {(x, y): c for x, y, c in days}
last = max([x for x,_,_ in days] or [WEEKS-1])
GREEN = ["#1b2145","#0e5c33","#00803b","#26a641","#39d353"]
grid = []  # (x, y, màu, số commit)
for x in range(WEEKS):
    for y in range(7):
        if days and x == last and (x, y) not in cells: continue  # ngày chưa tới
        c = cells.get((x, y), 0); q = c/top
        lv = 0 if not c else 1 if q <= .25 else 2 if q <= .5 else 3 if q <= .8 else 4
        grid.append((x, y, GREEN[lv], c))

# ---- thiên thạch đâm vào các ô có commit, ô vỡ rồi mọc lại ----
CYCLE, HITS = 14, 19  # giây mỗi vòng, số thiên thạch mỗi vòng
rm = random.Random(11)
active = [g for g in grid if g[3]]
hits = rm.sample(active, min(HITS, len(active)))
hit_pos = {(g[0], g[1]) for g in hits}
o.append('<linearGradient id="mtail" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="34" y2="-60"><stop stop-color="#fff3b0"/><stop offset=".3" stop-color="#ff8a2a" stop-opacity=".85"/><stop offset="1" stop-color="#d0306a" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="mglow"><stop stop-color="#fff"/><stop offset=".3" stop-color="#ffc45e" stop-opacity=".9"/><stop offset="1" stop-color="#ff5a1a" stop-opacity="0"/></radialGradient>')
def AN(attr, vals, keys, kind="animate"):
    extra = f' type="{attr}"' if kind == "animateTransform" else ""
    name = "transform" if extra else attr
    return (f'<{kind} attributeName="{name}"{extra} values="{";".join(map(str, vals))}" '
            f'keyTimes="{";".join(f"{k:.4f}" for k in keys)}" dur="{CYCLE}s" repeatCount="indefinite"/>')
def rect(x, y, fill, extra="", inner=""):
    return f'<rect x="{x}" y="{y}" width="11" height="11" rx="3" fill="{fill}"{extra}>{inner}</rect>'
for x, y, fill, _ in grid:
    if (x, y) not in hit_pos: o.append(rect(32+x*14, 80+y*14, fill))
meteors = []
for n, (x, y, fill, _) in enumerate(hits):
    t0 = .0071 + n*.0373  # lúc thiên thạch xuất hiện
    t = t0 + .1071        # lúc chạm ô
    pos = f'translate({37.5+x*14} {85.5+y*14})'
    cell = f'<g transform="{pos}"><g>' + AN("scale", [1,1,1.6,0,0,1.15,1], [0,t,t+.0057,t+.0214,.9,.9643,1], "animateTransform")
    cell += rect(-5.5, -5.5, fill, inner=AN("fill", [fill,fill,"#fff",fill,fill], [0,t,t+.005,t+.0286,1])) + '</g>'
    cell += rect(-5.5, -5.5, "#ff5a1a", ' opacity="0"', AN("opacity", [0,0,.8,0,0], [0,t+.0143,t+.025,t+.1429,1]))  # vết cháy
    cell += '<circle r="11" fill="url(#mglow)" opacity="0">' + AN("opacity", [0,0,1,0,0], [0,t,t+.0036,t+.0357,1]) + AN("r", [3,3,20,20], [0,t,t+.0357,1]) + '</circle>'
    cell += ('<ellipse rx="2" ry="1" fill="none" stroke="#ffc48a" stroke-width="1.2" opacity="0">' + AN("opacity", [0,0,1,0,0], [0,t,t+.0028,t+.05,1])
             + AN("rx", [2,2,24,24], [0,t,t+.05,1]) + AN("ry", [1,1,10,10], [0,t,t+.05,1]) + '</ellipse>')  # sóng xung kích
    for color, side in ((fill, -1), ("#ff8a2a", -1), (fill, 1), ("#ffc45e", 1)):  # mảnh vỡ
        dx, up = side*rm.randint(3, 20), rm.randint(8, 13)
        move = ["0 0","0 0",f"{dx//2} {-up}",f"{dx*3//4} -6",f"{dx} 9","0 0"]
        cell += (f'<circle r="1.5" fill="{color}" opacity="0">' + AN("opacity", [0,0,1,0,0], [0,t,t+.0028,t+.0714,1])
                 + AN("translate", move, [0,t,t+.0214,t+.0393,t+.0714,1], "animateTransform") + '</circle>')
    o.append(cell + '</g>')
    meteors.append(f'<g transform="{pos}"><g opacity="0">' + AN("opacity", [0,0,1,1,0,0], [0,t0,t0+.0215,t,t+.0057,1])
                   + '<g>' + AN("translate", ["68 -120","68 -120","0 0","0 0"], [0,t0,t,1], "animateTransform")
                   + f'<g transform="scale({rm.choice([1.01,1.14,1.27])})"><path d="M-3.5-2L34-60L3.5 2Z" fill="url(#mtail)"/>'
                     '<circle r="8" fill="url(#mglow)"/><circle r="3" fill="#fff8d8"/></g></g></g></g>')
o += meteors  # vẽ sau cùng để thiên thạch nằm trên mọi ô
# cột 2: commit mới nhất
o.append(T(388, 36, "Latest", 18))
if not latest: o.append(T(388, 89, "No public commits to show", 13, MUTED, 400))
end = 84 + 32*(len(latest)-1)
if len(latest) > 1: o.append(f'<path d="M394 84V{end}" stroke="#33407a" stroke-width="2"/>')
for i, (msg, when) in enumerate(latest):
    y = 84 + 32*i; pulse = '<animate attributeName="r" values="5;8;5" dur="2s" repeatCount="indefinite"/>' if i == 0 else ""
    o.append(f'<circle cx="394" cy="{y}" r="5" fill="{["#ffc48a","#8be9ff","#d8ccff","#e2e8f0"][i]}">{pulse}</circle>'
             + T(410, y+5, clean(msg)) + T(660, y+5, when, 13, MUTED, 400, True))
if len(latest) > 1: o.append(f'<circle r="3" fill="#fff"><animateMotion path="M394 {end}V84" dur="3s" repeatCount="indefinite"/></circle>')
# cột 3: chuỗi ngày và số liệu
o.append(T(718, 36, "– days" if best is None else f"{best:,} day{'' if best == 1 else 's'}", 18) + T(718, 58, "Longest streak", 13, MUTED, 400))
o.append('<circle cx="754" cy="128" r="50" fill="url(#glow)"><animate attributeName="r" values="46;54;46" dur="2s" repeatCount="indefinite"/></circle>')
A = "M0 0C-30 0-48-20-46-46C-44-68-28-76-24-94C-14-86-12-76-12-68C-4-82-10-104 6-122C8-98 24-88 36-72C44-62 48-52 46-40C44-16 28 0 0 0Z"
B = "M0 0C-30 0-47-20-45-46C-43-66-34-78-32-98C-20-88-15-76-13-66C-2-84-4-102-4-118C10-98 26-90 34-74C45-62 49-52 46-40C44-16 28 0 0 0Z"
o.append('<g transform="translate(754 170) scale(.75)">')
for scale, fill, d1, d2, dur in ((1,"#e8482b",A,B,1.3),(.78,"#ff8a3c",B,A,1),(.54,"#ffc45e",A,B,.8)):
    o.append(f'<path transform="scale({scale})" fill="{fill}" d="{d1}"><animate attributeName="d" values="{d1};{d2};{d1}" dur="{dur}s" repeatCount="indefinite"/></path>')
o.append('</g>')
o.append(T(754, 160, num(cur), 24, "#4a1406", 700).replace("<text ", '<text text-anchor="middle" ') + T(754, 190, "day streak", 12, "#ffc48a").replace("<text ", '<text text-anchor="middle" '))
ICON = ('<path d="M0-8L2.2-2.8L7.8-2.4L3.5 1.3L4.9 6.8L0 3.8L-4.9 6.8L-3.5 1.3L-7.8-2.4L-2.2-2.8Z"/>',
        '<circle cx="-4.5" cy="-5" r="2"/><circle cx="4.5" cy="-5" r="2"/><circle cy="6" r="2"/><path d="M-4.5-3Q-4.5 1 0 1Q4.5 1 4.5-3M0 1V4"/>',
        '<circle cx="-4.5" cy="-5" r="2"/><circle cx="-4.5" cy="5" r="2"/><circle cx="4.5" cy="5" r="2"/><path d="M-4.5-3V3M4.5 3V-2Q4.5-5 0-5M2-7.5L-.5-5L2-2.5"/>',
        '<circle r="7.5"/><path d="M-3.2 0L-1 2.3L3.4-2.3"/>')
for i, (label, val, color) in enumerate((("Stars", stars, "#ffd85e"), ("Forks", forks, "#8be9ff"), ("Pull requests", prs, "#d8ccff"), ("Closed issues", closed, "#7cc063"))):
    y = 88 + 32*i
    o.append(f'<g transform="translate(818 {y-4})" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">{ICON[i]}</g>'
             + T(834, y, label, 13, "#cbd5e1", 400) + T(950, y, num(val), 15, color, 700, True))
o.append('</g>')

o[0] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
o[2] = f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="24" fill="url(#bg)" stroke="#33407a" stroke-width="1.5"/>'
o[stars_at] = "".join(f'<circle class="s" style="animation-delay:{random.random()*3:.1f}s" cx="{random.randint(14,W-14)}" cy="{random.randint(14,H-14)}" r="{random.choice([.7,1,1.4])}" fill="#fff"/>' for _ in range(110))
o.append('</svg>')
open(OUT,"w",encoding="utf-8").write("\n".join(o))

# ---- thẻ social: mỗi thẻ một file SVG riêng để bấm được (GitHub không cho bấm bên trong ảnh) ----
SOC_DIR = os.environ.get("SOCIAL_DIR", "social")
SOC_COL = {"YouTube":"#FF0000","Facebook":"#1877F2","Telegram":"#38bdf8","WhatsApp":"#25d366","Gmail":"#EA4335","PayPal":"#0070BA"}
SOC_ICON = {  # logo 24x24 từ Simple Icons (CC0)
  "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
  "Facebook": "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z",
  "Telegram": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z",
  "WhatsApp": "M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z",
  "Gmail": "M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z",
  "PayPal": "M15.607 4.653H8.941L6.645 19.251H1.82L4.862 0h7.995c3.754 0 6.375 2.294 6.473 5.513-.648-.478-2.105-.86-3.722-.86m6.57 5.546c0 3.41-3.01 6.853-6.958 6.853h-2.493L11.595 24H6.74l1.845-11.538h3.592c4.208 0 7.346-3.634 7.153-6.949a5.24 5.24 0 0 1 2.848 4.686M9.653 5.546h6.408c.907 0 1.942.222 2.363.541-.195 2.741-2.655 5.483-6.441 5.483H8.714Z"}
def card_svg(name, handle, i):
    c = SOC_COL[name]; x = y = 6; cx, cy = x+46, y+38
    t = lambda tx, ty, txt, size, fill, w: f'<text x="{tx}" y="{ty}" style="font-size:{size}px;font-weight:{w};fill:{fill}">{txt}</text>'
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" width="304" height="88" viewBox="0 0 304 88">',
        "<style>text{font-family:'Segoe UI',Ubuntu,Helvetica,sans-serif}.ar{animation:ar 1.6s ease-in-out infinite}@keyframes ar{50%{transform:translateX(5px)}}</style>",
        f'<clipPath id="k"><rect x="{x}" y="{y}" width="292" height="76" rx="14"/></clipPath>',
        f'<rect x="{x}" y="{y}" width="292" height="76" rx="14" fill="{c}" fill-opacity=".14"><animate attributeName="fill-opacity" values=".11;.18;.11" dur="3.2s" repeatCount="indefinite"/></rect>',
        f'<g clip-path="url(#k)"><rect x="{x}" y="{y}" width="5" height="76" fill="{c}"/></g>',
        f'<circle cx="{cx}" cy="{cy}" r="22" fill="none" stroke="{c}" stroke-width="1.5"><animate attributeName="r" values="22;30" dur="2.4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".7;0" dur="2.4s" repeatCount="indefinite"/></circle>',
        f'<circle cx="{cx}" cy="{cy}" r="22" fill="{c}"/><g transform="translate({cx} {cy})"><path transform="translate(-12.5 -12.5) scale(1.04)" fill="#fff" d="{SOC_ICON[name]}"/></g>',
        t(x+82, y+34, html.escape(name), 17, c, 700), t(x+82, y+55, html.escape(handle), 12, "#848d97", 400),
        f'<g class="ar"><path d="M{x+262} {y+31}L{x+270} {y+38}L{x+262} {y+45}" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g></svg>'])
SHORT = {"YouTube":"yt","Facebook":"fb","Telegram":"tg","WhatsApp":"wa","Gmail":"mail","PayPal":"pp"}  # tên file: social/yt.svg ...
os.makedirs(SOC_DIR, exist_ok=True)
for i, (name, handle) in enumerate(SOCIAL):
    if name not in SOC_COL: raise SystemExit(f"Không có thẻ social tên {name}")
    open(os.path.join(SOC_DIR, SHORT[name] + ".svg"), "w", encoding="utf-8").write(card_svg(name, handle, i))
