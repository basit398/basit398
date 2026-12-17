#!/usr/bin/env python3
"""Animated "WANTED" poster GitHub profile SVG with live stats and a spinning ASCII devil fruit.

Env vars (set by the GitHub Action):
  ACCESS_TOKEN   - classic PAT, scopes: repo, read:user (private contributions count)
  FALLBACK_TOKEN - workflow token, used when the PAT is missing or expired
  USER_NAME      - GitHub login

`python main.py --test` renders with sample stats, no network, and runs the self-checks.
`python main.py --ascii` prints one fruit frame to the terminal for shape tuning.
"""
import os, re, sys, math, time, base64, datetime
from xml.sax.saxutils import escape

TEMPLATE, OUTPUT = "template.svg", "profile.svg"
SKILLS = ["JavaScript", "React", "Next.js", "Python", "FastAPI", "Django",
          "PostgreSQL", "MySQL", "SQLite"]
# Bounty in berries. Tune the weights here.
WEIGHTS = {"commits": 1000, "prs": 5000, "stars": 20000, "lines": 10}

# ---------------------------------------------------------------- devil fruit
COLS, ROWS, FRAMES = 56, 30, 36
FS, CW, LH = 8.4, 5.04, 9.2      # font size, char width (0.6em mono), line height in px
TILT = 0.38                       # radians the fruit leans toward the viewer (shows stem)
BRACES = 6                        # alternating { } swirls around the fruit
LIGHT = (lambda v: [c / math.sqrt(sum(x * x for x in v)) for c in v])([-0.55, 0.75, -0.65])
BODY = ".,-~:;=!*#$@"


def _brace_x(t, sign):
    """Horizontal offset of a brace stroke at height t in [-1, 1]. sign=-1 is '{', +1 is '}'."""
    cusp = -0.5 * math.exp(-(t / 0.12) ** 2)
    curl = 0.55 * max(0.0, (abs(t) - 0.6) / 0.4) ** 2
    return -sign * (cusp + curl)


def _braces():
    out = []
    for i in range(BRACES):
        uc, sign = 2 * math.pi * i / BRACES + 0.2, (-1 if i % 2 == 0 else 1)
        pts = []
        for k in range(61):
            t = -1 + 2 * k / 60
            v = t * 1.02
            pts.append((uc + 0.75 * _brace_x(t, sign) / max(math.cos(v), 0.35), v))
        out.append((uc, sign, pts))
    return out


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def build_mesh():
    """Object-space points: (x, y, z, nx, ny, nz, kind) kind 0=body, -1='{', 1='}', 2=stem/leaf."""
    U, V = 320, 160
    braces = _braces()
    grid, kinds = [], []
    for j in range(V + 1):
        v = -math.pi / 2 + math.pi * j / V
        row, krow = [], []
        for i in range(U):
            u = 2 * math.pi * i / U
            ridge, kind = 0.0, 0
            for uc, sign, pts in braces:
                if abs(_wrap(u - uc)) > 0.75 or abs(v) > 1.2:
                    continue
                d = min(math.hypot(_wrap(u - pu) * math.cos(v), v - pv) for pu, pv in pts)
                if d < 0.09:
                    ridge = max(ridge, 1 - d / 0.09)
                    if d < 0.05:
                        kind = sign
            r = (1 + 0.06 * ridge
                 - 0.22 * math.exp(-((math.pi / 2 - v) / 0.32) ** 2)     # stem dimple
                 - 0.08 * math.exp(-((math.pi / 2 + v) / 0.30) ** 2))    # base dimple
            row.append((r * math.cos(v) * math.sin(u), 0.9 * r * math.sin(v), r * math.cos(v) * math.cos(u)))
            krow.append(kind)
        grid.append(row); kinds.append(krow)

    mesh = []
    for j in range(1, V):
        for i in range(U):
            p = grid[j][i]
            a, b = grid[j][(i + 1) % U], grid[j][i - 1]
            c, d = grid[j + 1][i], grid[j - 1][i]
            du = [a[k] - b[k] for k in range(3)]
            dv = [c[k] - d[k] for k in range(3)]
            n = [dv[1] * du[2] - dv[2] * du[1], dv[2] * du[0] - dv[0] * du[2], dv[0] * du[1] - dv[1] * du[0]]
            ln = math.sqrt(sum(x * x for x in n)) or 1
            n = [x / ln for x in n]
            if sum(n[k] * p[k] for k in range(3)) < 0:
                n = [-x for x in n]
            mesh.append((*p, *n, kinds[j][i]))

    # curled stem: a tube along a bent path out of the top dimple
    def stem(s):
        return (0.3 * math.sin(s * 2.6) * s, 0.7 + 0.85 * s, 0.1 * s * s)
    for k in range(60):
        s = k / 59
        c, c2 = stem(s), stem(s + 0.02)
        tx = [c2[m] - c[m] for m in range(3)]
        lt = math.sqrt(sum(x * x for x in tx)) or 1
        tx = [x / lt for x in tx]
        a = [1, 0, 0] if abs(tx[0]) < 0.9 else [0, 0, 1]
        b1 = [tx[1] * a[2] - tx[2] * a[1], tx[2] * a[0] - tx[0] * a[2], tx[0] * a[1] - tx[1] * a[0]]
        lb = math.sqrt(sum(x * x for x in b1)); b1 = [x / lb for x in b1]
        b2 = [tx[1] * b1[2] - tx[2] * b1[1], tx[2] * b1[0] - tx[0] * b1[2], tx[0] * b1[1] - tx[1] * b1[0]]
        rad = 0.1 * (1 - 0.5 * s)
        for q in range(20):
            th = 2 * math.pi * q / 20
            n = [math.cos(th) * b1[m] + math.sin(th) * b2[m] for m in range(3)]
            mesh.append((*[c[m] + rad * n[m] for m in range(3)], *n, 2))

    # leaf: a flat teardrop off the stem, normal tilted up and out
    base, n = stem(0.45), [0.35, 0.55, -0.76]
    for k in range(70):
        s = k / 69
        half = 0.2 * math.sin(math.pi * s) ** 0.8
        for q in range(25):
            w = -half + 2 * half * q / 24
            x, y, z = base[0] + 0.7 * s, base[1] + 0.18 * s - 0.25 * s * s + w * 0.35, base[2] + w
            mesh.append((x, y, z, *n, 2))
    return mesh


def render_frames(mesh, frames=FRAMES):
    """Returns frames as lists of rows; each row is a list of (cls, char) cells (cls None = blank)."""
    ct, st = math.cos(TILT), math.sin(TILT)
    kx = 88.0
    ky = kx * CW / LH             # char cells are taller than wide: keep the fruit round
    out = []
    for f in range(frames):
        ang = 2 * math.pi * f / frames
        ca, sa = math.cos(ang), math.sin(ang)
        zbuf = [[0.0] * COLS for _ in range(ROWS)]
        cells = [[(None, " ")] * COLS for _ in range(ROWS)]
        for x, y, z, nx, ny, nz, kind in mesh:
            # spin around Y, then tilt around X
            x1, z1 = x * ca + z * sa, -x * sa + z * ca
            y2, z2 = y * ct - z1 * st, y * st + z1 * ct
            n1x, n1z = nx * ca + nz * sa, -nx * sa + nz * ca
            n2y, n2z = ny * ct - n1z * st, ny * st + n1z * ct
            ooz = 1 / (z2 + 4.2)
            px = int(COLS / 2 + x1 * kx * ooz)
            py = int(ROWS * 0.6 - y2 * ky * ooz)
            if not (0 <= px < COLS and 0 <= py < ROWS) or ooz <= zbuf[py][px]:
                continue
            if kind == 2:                               # thin parts: two-sided lighting
                if n2z > 0:
                    n1x, n2y, n2z = -n1x, -n2y, -n2z
            elif n2z > 0.15:                            # back face
                continue
            zbuf[py][px] = ooz
            lum = max(0.0, n1x * LIGHT[0] + n2y * LIGHT[1] + n2z * LIGHT[2]) * 0.88 + 0.12
            tone = 1 if lum < 0.35 else 2 if lum < 0.68 else 3
            if kind in (-1, 1):
                # braces read the right way round when they face us, mirrored on the far side
                ch = ("{" if kind == -1 else "}") if lum >= 0.35 else ":"
                cells[py][px] = (f"s{tone}", ch)
            else:
                cells[py][px] = (f"b{tone}", BODY[min(len(BODY) - 1, int(lum * len(BODY)))])
        out.append(cells)
    return out


def frames_svg(frames, x0, y0, lh=LH, group="cf", dur=None):
    dur = dur or DUR
    parts = []
    for i, cells in enumerate(frames):
        rows = []
        for r, row in enumerate(cells):
            runs, cur, buf = [], None, ""
            for cls, ch in row + [("END", "")]:
                if cls != cur and buf:
                    runs.append(f'<tspan class="{cur}">{escape(buf)}</tspan>' if cur else buf)
                    buf = ""
                cur, buf = cls, buf + ch
            line = "".join(runs).rstrip()
            if line:
                rows.append(f'<text x="{x0}" y="{y0 + r * lh:.1f}">{line}</text>')
        parts.append(f'<g class="{group}{f" {group}0" if i == 0 else ""}" style="animation-delay:{-i * dur / len(frames):.3f}s">{"".join(rows)}</g>')
    return "\n".join(parts)


DUR = 3.24                         # seconds per full turn

# ---------------------------------------------------------------- live stats
API = "https://api.github.com"


def _tokens():
    return [t for t in (os.environ.get("ACCESS_TOKEN", "").strip(),
                        os.environ.get("FALLBACK_TOKEN", "").strip()) if t]


def _req(method, path, tokens, **kw):
    import requests
    for i in range(6):
        r = requests.request(method, API + path, timeout=30,
                             headers={"Authorization": f"bearer {tokens[0]}", "User-Agent": "profile-card"}, **kw)
        if r.status_code == 401 and len(tokens) > 1:
            print("::warning::ACCESS_TOKEN rejected, falling back to the workflow token.")
            tokens.pop(0); continue
        if r.status_code in (200, 202, 204):
            return r
        if r.status_code in (401, 403) and "rate limit" not in r.text.lower():
            raise SystemExit(f"Auth failed (HTTP {r.status_code}): token missing, expired or lacks repo + read:user.")
        time.sleep(2 ** i)
    raise RuntimeError(f"{method} {path} failed: HTTP {r.status_code} {r.text[:200]}")


def gql(query, tokens, **variables):
    data = _req("POST", "/graphql", tokens, json={"query": query, "variables": variables}).json()
    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return data["data"]


def fetch_stats(login):
    tokens = _tokens()
    if not tokens:
        raise SystemExit("No token: set the ACCESS_TOKEN secret (classic PAT, scopes repo + read:user).")
    user = gql("""query($login:String!){ user(login:$login){ createdAt pullRequests{ totalCount } } }""",
               tokens, login=login)["user"]
    repos, cursor = [], None
    while True:
        page = gql("""query($login:String!,$c:String){ user(login:$login){
            repositories(first:100, after:$c, ownerAffiliations:OWNER, isFork:false){
              pageInfo{ hasNextPage endCursor } nodes{ nameWithOwner stargazerCount } } } }""",
                   tokens, login=login, c=cursor)["user"]["repositories"]
        repos += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    commits, year, now = 0, int(user["createdAt"][:4]), datetime.datetime.now(datetime.timezone.utc)
    for y in range(year, now.year + 1):
        c = gql("""query($login:String!,$f:DateTime!,$t:DateTime!){ user(login:$login){
            contributionsCollection(from:$f,to:$t){ totalCommitContributions restrictedContributionsCount } } }""",
                tokens, login=login, f=f"{y}-01-01T00:00:00Z", t=f"{y}-12-31T23:59:59Z")
        cc = c["user"]["contributionsCollection"]
        commits += cc["totalCommitContributions"] + cc["restrictedContributionsCount"]

    # ponytail: per-repo contributor stats, GitHub caps these at 10k commits per repo; fine for a profile card
    lines = 0
    for r in repos:
        for _ in range(5):
            res = _req("GET", f"/repos/{r['nameWithOwner']}/stats/contributors", tokens)
            if res.status_code == 202:              # GitHub is still computing; ask again shortly
                time.sleep(3); continue
            for c in (res.json() if res.status_code == 200 else []) or []:
                if (c.get("author") or {}).get("login", "").lower() == login.lower():
                    lines += sum(w["a"] for w in c["weeks"])
            break
    return {"repos": len(repos), "commits": commits, "prs": user["pullRequests"]["totalCount"],
            "stars": sum(r["stargazerCount"] for r in repos), "lines": lines}


# ---------------------------------------------------------------- poster
def bounty(s):
    return sum(s[k] * w for k, w in WEIGHTS.items())


def bounty_svg(value, x, y, advance=31, comma=14, h=48):
    """Odometer: each digit is a 0-9 column that rolls to its value on load, clipped to one row."""
    out, cx = [], x
    for i, ch in enumerate(f"{value:,}"):
        if ch == ",":
            out.append(f'<text class="bty" x="{cx + 2}" y="{y}">,</text>')
            cx += comma; continue
        d = int(ch)
        stack = "".join(f'<tspan x="{cx + advance / 2}" y="{y + k * h}">{k}</tspan>' for k in range(10))
        out.append(f'<text class="bty dg" text-anchor="middle" '
                   f'style="transform:translateY({-d * h}px);animation-delay:{0.9 + i * 0.07:.2f}s">{stack}</text>')
        cx += advance
    return f'<g clip-path="url(#bclip)">{"".join(out)}</g>'


def stats_svg(s, x, y):
    cols = [("REPOS", s["repos"]), ("COMMITS", s["commits"]), ("PRS", s["prs"]),
            ("STARS", s["stars"]), ("LINES", s["lines"])]
    out = []
    for i, (label, v) in enumerate(cols):
        cx = x + i * 80
        val = f"{v / 1000:.1f}k" if v >= 10000 else f"{v:,}"
        out.append(f'<g class="in" style="--d:{1.3 + i * 0.06:.2f}s">'
                   f'<text class="lbl" x="{cx}" y="{y}">{label}</text>'
                   f'<text class="val" x="{cx}" y="{y + 24}">{val}</text></g>')
    return "".join(out)


def chips_svg(skills, x, y, maxw=396, cw=6.6, h=24, gap=8):
    out, cx, cy = [], x, y
    for i, sk in enumerate(skills):
        w = len(sk) * cw + 20
        if cx + w > x + maxw:
            cx, cy = x, cy + h + gap
        out.append(f'<g class="chip in" style="--d:{1.6 + i * 0.05:.2f}s">'
                   f'<rect x="{cx}" y="{cy}" width="{w:.1f}" height="{h}" rx="3"/>'
                   f'<text x="{cx + 10}" y="{cy + 16}">{escape(sk)}</text></g>')
        cx += w + gap
    return "".join(out)


# ---------------------------------------------------------------- ASCII ocean
# Great-Wave style sea: three ridges of crests travel left, back ones slower (parallax). Each
# crest swells as it nears the left third, throws a curling lip with foam claws, then settles.
# Everything is periodic over the card width and the loop, so the last frame flows into the first.
SEA_W, SEA_CW, SEA_LH, SEA_ROWS, SEA_TOP = 864, 5.4, 9, 26, 584
SEA_FRAMES, SEA_DUR = 96, 8.0     # 12 fps
#          baseline, amplitude, crests per width, curl radius, crest phase px
LAYERS = [(618, 12, 9, 0, 30), (650, 24, 7, 0, 90), (688, 40, 5, 8, 200), (735, 64, 4, 16, 120), (810, 130, 2, 46, 0)]
HERO = len(LAYERS) - 1
SEA_PEAK = 250                    # x where crests reach full height


def _hash(*v):
    return (math.sin(sum(x * p for x, p in zip(v, (12.9898, 78.233, 37.719, 9.151)))) * 43758.5453) % 1


def _wob(L, xc, s):
    """Uneven -1..1 wobble along the card, fixed to position so the loop stays seamless."""
    return sum(math.sin(2 * math.pi * m * xc / SEA_W + 6.28 * _hash(L, s, m)) for m in (1, 3, 5)) / 2.2


def _layer_hit(L, x, y, t):
    """Material of ridge L at pixel (x, y): None, ('w', stripe), ('f',)."""
    base, A0, n, R0, ph = LAYERS[L]
    P = SEA_W / n
    shift = P * t + ph                                   # crests move left one period per loop
    k = math.floor((x + shift) / P + 0.3)
    xc = k * P - shift                                   # nearest crest, a little ahead of x
    grow = 0.55 + 0.45 * math.cos(2 * math.pi * (1 if L == HERO else 2) * (xc - SEA_PEAK - (0 if L == HERO else 140 * L + 60)) / SEA_W)
    grow = max(0.25, grow * (1 + 0.38 * _wob(L, xc, 1)))      # each crest a different height
    A, R = A0 * grow, R0 * max(0.0, grow - 0.35) / 0.65 * (1 + 0.35 * _wob(L, xc, 4))
    front = 0.3 + 0.1 * _wob(L, xc, 2)                        # how steep the face is
    back = 2.4 + 0.9 * _wob(L, xc, 3)                         # how long the back slope runs
    dx = x - xc
    if dx >= 0:
        h = A * max(0.0, 1 - dx / ((1 - front) * P)) ** back
    else:
        h = A * max(0.0, 1 + dx / (front * P)) ** 1.6
    u = 2 * math.pi * (x + shift) / P                         # chop riding with the swell
    chop = (abs(math.sin(7 * u + L)) + 0.6 * abs(math.sin(13 * u + 2 * L)) - 0.9) * 0.1 * A0 \
        + 0.06 * A0 * math.sin(2 * math.pi * (17 * x / SEA_W + 3 * t) + L)
    top = base - h - chop * (0.4 + h / A0)
    if y < top and h > 0.65 * A and -0.12 * P < dx < 0.05 * P and top - y < 0.2 * A \
            and _hash(L, int(dx // 6), int((top - y) // 7), int(xc // 30)) < 0.1:
        return ("f",)                                         # spray thrown off the crest
    if R > 3:                                            # curling lip, breaking to the left
        cx, cy = xc - 0.85 * R, base - A + 0.95 * R
        d = math.hypot(x - cx, y - cy)
        phi = math.degrees(math.atan2(cy - y, x - cx)) % 360
        if phi < 20:
            phi += 360
        if 40 <= phi <= 275:
            span = (phi - 40) / 235
            tk = R * 0.6 * (1 - span) ** 0.8 + 2
            if abs(d - R) < tk / 2:
                return ("f",) if d > R - tk / 6 or _hash(L, int(phi / 7)) < 0.3 else ("e",)
            if d < R - tk / 2 and y > cy - R:            # the hollow under the lip
                return ("h",)
        for j in range(5 if R > 18 else 0):              # foam claws along the outer edge
            a = math.radians(70 + j * 38)
            r = R * (0.42 - 0.06 * j)
            fx, fy = cx + (R + 2) * math.cos(a), cy - (R + 2) * math.sin(a)
            if math.hypot(x - fx, y - fy) < r * 0.5:
                return ("f",)
    if y < top:
        return None
    depth = y - top
    if h > 0.6 * A0 and depth < 14 * (h / A0 - 0.6) / 0.4 + 2:
        return ("f",)                                    # whitecap on the crest
    if depth < 4:
        return ("e",)                                    # bright surface line
    if -0.1 * P < dx < 0.12 * P and depth < 30 and h > 0.5 * A and _hash(L, int(dx // 8), int(depth // 7), int(xc // 30)) < 0.26:
        return ("f",)                                    # spatter riding near the crest
    return ("s",) if ((depth + 0.1 * dx) / 13) % 1 < 0.28 else ("b",)


def render_sea(frames=SEA_FRAMES):
    cols = int(SEA_W / SEA_CW)
    subs = [(0.3, 0.25), (0.7, 0.25), (0.3, 0.75), (0.7, 0.75)]
    out = []
    for f in range(frames):
        t = f / frames
        cells = []
        for r in range(SEA_ROWS):
            row = []
            for c in range(cols):
                hits = []
                for sx, sy in subs:
                    x, y = (c + sx) * SEA_CW, SEA_TOP + (r + sy) * SEA_LH
                    for L in range(HERO, -1, -1):        # front to back
                        m = _layer_hit(L, x, y, t)
                        if m:
                            hits.append((L, m))
                            break
                    else:
                        hits.append(None)
                got = [h for h in hits if h]
                if not got:
                    # spray off the crests, flickering
                    row.append((None, " "))
                    continue
                rank = {"f": 3, "e": 2, "s": 1, "b": 0, "h": -1}
                L, m = max(got, key=lambda h: (h[0], rank[h[1][0]]))
                kind = m[0]
                if kind == "h":
                    row.append((None, " "))
                    continue
                if kind == "b":
                    row.append((f"w{L}", " .,:="[L]))
                    continue
                if kind == "f":
                    foam = sum(1 for h in got if h[0] == L and h[1][0] == "f")
                    ch = "@" if foam == 4 else "#" if foam == 3 else "*" if foam == 2 else "o"
                else:
                    upper = any(h and h[0] == L and h[1][0] == kind for h in hits[:2])
                    lower = any(h and h[0] == L and h[1][0] == kind for h in hits[2:])
                    ch = "~" if upper and lower else "-" if kind == "s" else "'" if upper else "_" if kind == "e" else "."
                cls = f"{'w' if kind == 's' else kind}{L}"
                row.append((cls, ch))
            cells.append(row)
        out.append(cells)
    return out


def fonts_css():
    def face(name, path):
        b64 = base64.b64encode(open(path, "rb").read()).decode()
        return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    return face("Rye", "fonts/rye.woff2") + face("JBM", "fonts/jbmono.woff2")


def build(stats, login):
    frames = render_frames(build_mesh())
    svg = open(TEMPLATE, encoding="utf-8").read()
    for k, v in {
        "{{FONTS}}": fonts_css(),
        "{{FRUIT}}": frames_svg(frames, 73, 172),
        "{{BOUNTY}}": bounty_svg(bounty(stats), 444, 334),
        "{{STATS}}": stats_svg(stats, 404, 386),
        "{{CHIPS}}": chips_svg(SKILLS, 404, 444),
        "{{LOGIN}}": escape(login),
        "{{SEA}}": frames_svg(render_sea()[::-1], 0, SEA_TOP + 8, lh=SEA_LH, group="of", dur=SEA_DUR),
    }.items():
        svg = svg.replace(k, v)
    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(svg)
    return svg, frames


SAMPLE = {"repos": 23, "commits": 1287, "prs": 96, "stars": 41, "lines": 184302}

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if "--ascii" in sys.argv:
        f = render_frames(build_mesh(), frames=8)[int(sys.argv[-1]) if sys.argv[-1].isdigit() else 0]
        print("\n".join("".join(ch for _, ch in row) for row in f))
    elif "--sea" in sys.argv:
        f = render_sea()[int(sys.argv[-1]) if sys.argv[-1].isdigit() else 0]
        print("\n".join("".join(ch for _, ch in row) for row in f))
    elif "--test" in sys.argv:
        svg, frames = build(SAMPLE, "abdulbasit")
        assert bounty(SAMPLE) == 4_430_020
        assert not re.search(r"{{[A-Z]+}}", svg) and svg.count('class="cf') == FRAMES
        assert all(any(c[0] and c[0][0] == "s" for row in fr for c in row) for fr in frames), "swirls missing"
        top = min(r for r, row in enumerate(frames[0]) if any(c[0] for c in row))
        assert 2 <= top <= 10, f"fruit/stem should start near the top, starts at row {top}"
        print(f"ok: {len(svg) / 1024:.0f} KB, bounty {bounty(SAMPLE):,}")
    else:
        login = os.environ.get("USER_NAME") or sys.exit("Set USER_NAME.")
        s = fetch_stats(login)
        print(s, f"bounty {bounty(s):,}")
        build(s, login)
