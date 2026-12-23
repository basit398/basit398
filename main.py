"""Builds profile.svg: a One Piece bounty poster printed like a woodblock, with live GitHub stats.

    python main.py          real stats (needs USER_NAME and a token, see SETUP.md)
    python main.py --test   sample stats plus self-checks, no network

template.svg holds the layout, sea.py draws the waves, story.py the opening (hero frames in assets/hero.json), assets/fruit.json is the spinning fruit (see fruit.py)
and assets/paper.webp the aged paper."""
import math, os, re, sys, json, time, base64, random, datetime
import xml.dom.minidom
from xml.sax.saxutils import escape

import sea, story

TEMPLATE, OUTPUT, FRUIT = "template.svg", "profile.svg", "assets/fruit.json"
# Each heading takes the colour of its tier on the fruit.
SKILLS = [("Front end", "JavaScript, React, Next.js", "#a02c80"), ("Back end", "Python, FastAPI, Django", "#623ac4"),
          ("Databases", "PostgreSQL, MySQL, SQLite", "#93500a")]
# Bounty in berries. Tune the weights here.
WEIGHTS = {"commits": 1000, "prs": 5000, "stars": 20000, "lines": 10}
W, H = 860, 1200
SPIN = 8.0                         # seconds per full turn of the fruit
REVEAL = story.T["end"] + .5       # when the poster shows after the opening story; its beats are in story.py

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


def bounty_svg(value, x, y, advance=54, comma=22, h=90):
    """Odometer: each digit is a 0-9 column that rolls to its value on load, clipped to one row."""
    out, cx = [], x
    text = f"{value:,}"
    k = min(1, 520 / sum(comma if c == "," else advance for c in text))      # long bounties shrink to fit
    for i, ch in enumerate(text):
        if ch == ",":
            out.append(f'<text class="bty" x="{cx + 1}" y="{y}">,</text>')
            cx += comma; continue
        d = int(ch)
        stack = "".join(f'<tspan x="{cx + advance / 2}" y="{y + n * h}">{n}</tspan>' for n in range(10))
        out.append(f'<text class="bty dg" text-anchor="middle" '
                   f'style="transform:translateY({-d * h}px);animation-delay:{0.7 + i * 0.07:.2f}s">{stack}</text>')
        cx += advance
    return f'<g transform="translate({x} {y}) scale({k:.3f}) translate({-x} {-y})"><g clip-path="url(#bclip)">{"".join(out)}</g></g>'


def stats_svg(s, xs, y):
    cols = [("Commits", s["commits"]), ("Pull requests", s["prs"]), ("Repositories", s["repos"]),
            ("Stars", s["stars"]), ("Lines of code", s["lines"])]
    return "".join(f'<text class="val" x="{x}" y="{y}">{f"{v / 1000:.1f}k" if v >= 100000 else f"{v:,}"}</text>'
                   f'<text class="lbl" x="{x}" y="{y + 22}">{label}</text>' for x, (label, v) in zip(xs, cols))


def skills_svg(xs, y):
    return "".join(f'<text class="sec" style="fill:{c}" x="{x}" y="{y}">{a}</text><text class="lbl" x="{x}" y="{y + 23}">{escape(b)}</text>'
                   for x, (a, b, c) in zip(xs, SKILLS))


def fruit_svg(x, y, w):
    frames = json.load(open(FRUIT)); n = len(frames)
    return "".join(f'<image class="ff{" ff0" if i == 0 else ""}" style="animation-delay:{(i - n) * SPIN / n:.3f}s" x="{x}" y="{y}" '
                   f'width="{w}" height="{w}" href="data:image/webp;base64,{b}"/>' for i, b in enumerate(frames)), n


def paper_edge(m=7):
    """Torn outline of the sheet, the same every build."""
    rng, pts = random.Random(5), []
    j = lambda: rng.uniform(0, m) * (2 if rng.random() < .07 else 1)
    pts += [(x, 2 + j()) for x in range(6, W - 6, 11)] + [(W - 2 - j(), y) for y in range(6, H - 6, 11)]
    pts += [(x, H - 2 - j()) for x in range(W - 6, 6, -11)] + [(2 + j(), y) for y in range(H - 6, 6, -11)]
    return sea.path(pts)


def fonts_css():
    def face(name, path):
        b64 = base64.b64encode(open(path, "rb").read()).decode()
        return f"@font-face{{font-family:'{name}';src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    return face("UL", "fonts/ultra.woff2") + face("ZS", "fonts/zilla.woff2")


def splash_svg():
    rng = random.Random(3)
    return "".join(f'<circle class="plop" style="--x:{rng.uniform(-190, 190):.0f}px;--y:{rng.uniform(-190, -50):.0f}px" cx="{rng.uniform(350, 510):.0f}" cy="545" '
                   f'r="{rng.uniform(3, 10):.1f}" fill="{sea.FOAM}" stroke="{sea.INK}" stroke-width="1.5"/>' for _ in range(26))


def build(stats, login):
    fruit, n = fruit_svg(242, 226, 376)
    waves = [f'<g class="live">{sea.layer(i, -60, 690)}</g><g class="still">{sea.layer(i, -60, 690, False)}</g>'
             for i in range(len(sea.LAYERS))]
    svg = open(TEMPLATE, encoding="utf-8").read()
    for k, v in {
        "{{FONTS}}": fonts_css(), "{{SEACSS}}": sea.CSS, "{{EDGE}}": paper_edge(),
        "{{SPIN}}": f"{SPIN:g}", "{{SHOWN}}": f"{100 / n:.4f}",
        "{{SEA_BACK}}": "".join(waves[:3]), "{{FRUIT}}": fruit, "{{PAPER}}": base64.b64encode(open("assets/paper.webp", "rb").read()).decode(), "{{SPLASH}}": splash_svg(), "{{INTRO}}": story.intro(SKILLS), "{{BOAT}}": story.boat(), "{{STORYCSS}}": story.CSS, "{{REVEAL}}": f"{REVEAL:g}", "{{COLLAR}}": sea.collar(306, 560, 546), "{{SEA_MID}}": waves[3], "{{SEA_FRONT}}": waves[4],
        "{{BOUNTY}}": bounty_svg(bounty(stats), 122, 902),
        "{{STATS}}": stats_svg(stats, (52, 212, 382, 552, 682), 1000),
        "{{SKILLS}}": skills_svg((52, 332, 602), 1070),
        "{{LOGIN}}": escape(login),
    }.items():
        svg = svg.replace(k, v)
    with open(OUTPUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
    return svg, n


SAMPLE = {"repos": 23, "commits": 1287, "prs": 96, "stars": 41, "lines": 184302}

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if "--test" in sys.argv:
        svg, n = build(SAMPLE, "abdulbasit")
        xml.dom.minidom.parseString(svg.encode())
        assert bounty(SAMPLE) == 4_430_020
        assert not re.search(r"{{[A-Z_]+}}", svg) and svg.count('class="ff') == n
        assert svg.count('class="run"') == len(sea.LAYERS)
        print(f"ok: {len(svg) / 1024:.0f} KB, bounty {bounty(SAMPLE):,}, {n} fruit frames")
    else:
        login = os.environ.get("USER_NAME") or sys.exit("Set USER_NAME.")
        s = fetch_stats(login)
        print(s, f"bounty {bounty(s):,}")
        build(s, login)
