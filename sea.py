"""Great Wave style sea, drawn as SVG paths that behave like water. Waves travel right to left.
Each wave lives a cycle: it swells, steepens, curls over, crashes into foam and sinks back.
Each layer is a tile of uneven waves, repeated and slid by exactly one tile, so the loop has no seam."""
import math, random

TILE = 960
FOAM, INK = "#f6eed8", "#10203f"
#          baseline, size, crests, seconds per tile, water, stripe, inside of the curl
LAYERS = [(418, .42, 7, 80, "#8fb0c4", "#b4cbd3", "#7fa3ba"),
          (446, .62, 5, 60, "#5f8db5", "#8db1c9", "#4d7ba5"),
          (482, .88, 4, 44, "#3a6da3", "#6f9cc2", "#2d5a8e"),
          (540, 1.12, 3, 33, "#24508c", "#5b8abb", "#1b4078"),
          (606, 1.42, 2, 24, "#173768", "#4676ae", "#102a54")]
# life of a wave:  when, height, curl, foam, crash foam.  Slow to build, quick to break.
LIFE = [(0, .42, 0, .22, .25), (.18, .60, .10, .28, 0), (.36, .86, .32, .45, 0), (.52, 1.05, .62, .78, 0),
        (.64, 1.12, .95, 1, .1), (.74, .98, 1.18, 1.1, .75), (.84, .64, 1.24, .95, 1), (.92, .46, .7, .55, .65), (1, .42, 0, .22, .25)]
STILL = 4                             # the moment shown when nothing moves


def bez(p, n=24):
    out = []
    for i in range(n + 1):
        t = i / n; a, b, c, d = (1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3
        out.append(tuple(a * p[0][k] + b * p[1][k] + c * p[2][k] + d * p[3][k] for k in (0, 1)))
    return out


def path(pts, close=True, dp=1):
    return "M" + "L".join(f"{x:.{dp}f} {y:.{dp}f}" for x, y in pts) + ("Z" if close else "")


def at(pts, t):
    f = max(0, min(1, t)) * (len(pts) - 1); i = min(int(f), len(pts) - 2); f -= i
    return tuple(pts[i][k] + (pts[i + 1][k] - pts[i][k]) * f for k in (0, 1))


def claw(x, y, ang, ln, w):
    """A hooked finger of foam: starts at (x, y), reaches along ang, curls down at the tip."""
    c, s = math.cos(ang), math.sin(ang)
    P = lambda u, v: f"{x + u * c - v * s:.1f} {y + u * s + v * c:.1f}"
    return (f"M{P(-w * .3, -w)}C{P(ln * .5, -w * 1.5)} {P(ln * 1.05, -w * .9)} {P(ln, w * 1.5)}"
            f"C{P(ln * .85, w * .3)} {P(ln * .5, w * .2)} {P(0, w)}Z")


def soft(pts):
    """Smooth closed ribbon through few points, so the file stays small."""
    m = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(pts, pts[1:])]
    return (f"M{pts[0][0]:.0f} {pts[0][1]:.0f}" + "".join(f"Q{p[0]:.0f} {p[1]:.0f} {q[0]:.0f} {q[1]:.0f}" for p, q in zip(pts[1:-1], m[1:-1] + [pts[-1]])))


def disc(x, y, r):
    return f"M{x - r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 1 {2 * r:.1f} 0a{r:.1f} {r:.1f} 0 1 1 {-2 * r:.1f} 0Z"


def crest(seed, z, life):
    """One wave around (0, 0) at one moment of its life: the paths that draw it, always with the same points."""
    _, h, k, foam, wash = life
    rng = random.Random(seed); j = rng.uniform
    H, lean, back = 124 * h * j(.92, 1.08), j(-10, 12), j(200, 290)
    lerp = lambda a, b: a + (b - a) * k
    tip = (lerp(-12, -88 + j(-12, 8)), -H * max(.10, 1 - .10 * k - .46 * k * k))
    neck = (lerp(-66, -24 + lean), -H * lerp(.52, .47))
    face = bez([(-210, 6), (lerp(-140, -108), 4), (lerp(-100, -30), lerp(-H * .24, -4)), neck], 12) \
        + bez([neck, (lerp(-46, -20) + lean * k, -H * lerp(.80, .75)), (lerp(-34, -56), -H * lerp(1.0, .82)), tip], 12)[1:]
    crown = bez([(12 + lean, -H), (lerp(4, -30), -H - 13 * h), (tip[0] - 9 * k, tip[1] - H * .40 * min(k, 1)), tip], 12)
    slope = bez([(back, 8), (back * .55, 4), (lerp(66, 78), -H * lerp(1.0, .80)), (12 + lean, -H)], 12)
    rear = slope + crown[1:]
    hollow = bez([tip, (tip[0] - 4, tip[1] * .55), (tip[0] - 14, -6), (-168, 6)], 10) + face[1:]
    # stripes sweep up the face and into the curl
    n = 3 if z < .7 else 5 if z < 1 else 7
    Q = 8; L = [at(face, q / Q) for q in range(Q + 1)]; R = [at(rear, q / Q) for q in range(Q + 1)]
    mix = lambda q, s: (L[q][0] + (R[q][0] - L[q][0]) * s, L[q][1] + (R[q][1] - L[q][1]) * s)
    ribbon = lambda qs, s, w: soft([mix(q, s - w(q)) for q in qs] + [mix(q, s + w(q)) for q in qs][::-1]) + "Z"
    stripes = "".join(ribbon(range(Q + 1), (i + .55 + j(-.12, .12)) / (n + .3), lambda q: .15 / n * math.sin(math.pi * q / Q) ** .7) for i in range(n))
    # foam torn down the back of the wave
    lace = "".join(ribbon(range(4, 8), s + j(-.04, .04), lambda q, a=j(.02, .045): a * foam * (q - 4) / 3) for s in (.42, .62, .80, .93)[z < .8:])
    # the lip: rounded foam above, long hooked fingers reaching out and down
    m = 8 if z < .7 else 7 if z < 1 else 10
    lumps, claws = [], ""
    for i in range(m):
        t = i / (m - 1); x, y = at(crown, .98 * t)
        lumps.append((x + j(-2, 2), y + 3 + j(-2, 2), (5 + 7 * math.sin(math.pi * (.12 + .7 * t))) * j(.65, 1.3) * foam * (1.25 if z < .7 else 1)))
        ang = math.radians(-160 - 84 * t * min(1, k + .15) + j(-16, 16)); big = j(26, 44) if i % 2 else j(16, 28)
        ln = big * (.55 + .6 * t) * foam ** 1.3; w = j(3.4, 5) * foam ** .5
        claws += claw(x, y, ang, ln, w)
        if z > .8:                                                              # each finger splits
            bx, by = x + math.cos(ang) * ln * .5, y + math.sin(ang) * ln * .5
            claws += claw(bx, by, ang + .75, ln * .55, w * .7) + claw(bx, by, ang - .8, ln * .5, w * .65)
            claws += claw(x + 8, y + 8, ang - .7, ln * .7, w * .8)
    for t in (.74, .84, .93):
        x, y = at(slope, t); lumps.append((x, y + 2, 9 * (t - .5) * j(1.2, 2.2) * foam))
    lip = claws + "".join(disc(*c) for c in lumps)
    curls = "".join(f"M{x - r * .6:.1f} {y + r * .5:.1f}a{r * .8:.1f} {r * .8:.1f} 0 0 0 {r * 1.15:.1f} {-r * .15:.1f}" for x, y, r in lumps[1:m:2])
    # where the lip lands: a boil of foam
    n = 12 if z > .8 else 7; up = [math.sin(math.pi * i / n) for i in range(n + 1)]
    pts = [(-215 + 200 * i / n + j(-5, 5), 8 - (32 * u * j(.55, 1.2)) * wash) for i, u in enumerate(up)]
    boil = f"M{pts[0][0]:.0f} 9L{pts[0][0]:.0f} {pts[0][1]:.1f}" + "".join(
        f"A{math.dist(a, b) * .56:.1f} {math.dist(a, b) * .56:.1f} 0 0 1 {b[0]:.0f} {b[1]:.1f}" for a, b in zip(pts, pts[1:])) + f"L{pts[-1][0]:.0f} 9Q-115 16 {pts[0][0]:.0f} 9Z"
    for i in range(2, n - 1, 2 if z > .8 else 9):                               # jets thrown up by the crash
        boil += claw(pts[i][0], pts[i][1] + 5, math.radians(-90 + (pts[i][0] + 100) * .6 + j(-15, 15)), (8 + 30 * up[i] * j(.5, 1.2)) * wash, 5 * wash)
    return dict(body=path(face + rear[::-1], 1, 0), hollow=path(hollow, 1, 0), line=path(face[5:] + rear[::-1][:-6], False),
                stripes=stripes, lace=lace, lip=lip, curls=curls, boil=boil, wash=wash, crown=at(crown, .7))


def wave(seed, z, colours, moving):
    """A whole wave: its paths, morphing through LIFE if it moves. Far-off waves just hold one pose."""
    moving = moving and z > .8
    water, stripe, dark = colours
    rng = random.Random(seed + 1); dur = rng.uniform(7.5, 10.5) * z ** .4; start = rng.random()
    still = STILL if z > .8 else rng.randrange(1, 6)
    frames = [crest(seed, z, l) for l in LIFE]
    def tag(name, style, extra=""):
        base = f'<path d="{frames[still][name]}" {style}'
        if not moving: return base + (f' opacity="{frames[still]["wash"]}"' if name == "boil" else "") + "/>"
        times = ";".join(f"{l[0]:g}" for l in LIFE)
        go = f'keyTimes="{times}" dur="{dur:.2f}s" begin="{-start * dur:.2f}s" repeatCount="indefinite"/>'
        fade = f'<animate attributeName="opacity" values="{";".join(f"{min(1, f["wash"] * 1.6):.2g}" for f in frames)}" {go}' if name == "boil" else ""
        return base + f'><animate attributeName="d" values="{";".join(f[name] for f in frames)}" {go}{fade}</path>'
    edge = f'fill="{FOAM}" stroke="{INK}" stroke-width="{(2.6 if z > .8 else 1.7) / z:.2f}" stroke-linejoin="round" paint-order="stroke"'
    out = [tag("hollow", f'fill="{dark}"'), tag("body", f'fill="{water}"'),
           tag("line", f'fill="none" stroke="{INK}" stroke-width="{1.5 / z:.2f}"'), tag("stripes", f'fill="{stripe}"'),
           tag("lace", f'fill="{FOAM}"'), tag("lip", edge)]
    if z > .8: out.append(tag("curls", f'fill="none" stroke="#8fb0c4" stroke-width="{2 / z ** .5:.1f}" stroke-linecap="round"'))
    out.append(tag("boil", edge))
    if z > 1 and moving:                                                       # spray is thrown as the lip breaks, then falls
        x0, y0 = frames[4]["crown"]
        for i in range(9):
            x, y = x0 + rng.uniform(-30, 34), y0 + rng.uniform(-14, 10); late = rng.uniform(.54, .72)
            out.append(f'<circle class="sp" style="--x:{rng.uniform(-95, -25):.0f}px;--y:{rng.uniform(-52, -14):.0f}px;'
                       f'animation-duration:{dur:.2f}s;animation-delay:{(late - start - 1) * dur:.2f}s" '
                       f'cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(1.2, 3.8):.1f}" fill="{FOAM}"/>')
    return "".join(out)


def layer(i, x0, bottom, moving=True):
    base, z, n, dur, water, stripe, dark = LAYERS[i]
    rng = random.Random(40 + i); one = []
    chop = [(x, base - 2 * z + 3 * z * math.sin(2 * math.pi * x * (n * 3) / TILE) + 2 * z * math.sin(2 * math.pi * x * (n * 5) / TILE + i))
            for x in range(0, TILE + 1, 8)]
    lines = "".join("M" + "L".join(f"{x} {base + z * dy + 3 * z * math.sin(2 * math.pi * x * (n * 2) / TILE + dy):.1f}" for x in range(0, TILE + 1, 12))
                    for dy in (16, 32, 50))
    one.append(f'<path d="{path(chop + [(TILE + 1, chop[-1][1]), (TILE + 1, bottom), (0, bottom)])}" fill="{water}"/>'
               f'<path d="{lines}" fill="none" stroke="{stripe}" stroke-width="{2.4 * z:.1f}" opacity=".75"/>')
    # drifting foam left behind by earlier waves
    flecks = "".join(f"M{x:.0f} {base + z * dy:.0f}q{w * .5:.0f} {-3 * z:.0f} {w:.0f} 0" for x, dy, w in
                     ((rng.uniform(10, TILE - 90), rng.uniform(8, 46), rng.uniform(12, 46) * z) for _ in range(16)))
    one.append(f'<path d="{flecks}" fill="none" stroke="{FOAM}" stroke-width="{2.6 * z:.1f}" stroke-linecap="round" opacity=".8"/>')
    xs = sorted(((k + .5 + rng.uniform(-.18, .18)) * TILE / n for k in range(n)), reverse=True)
    for c, x in enumerate(xs):
        s = z * rng.uniform(.78, 1.18); sx = s * rng.uniform(.92, 1.18)
        one.append(f'<g transform="translate({x:.0f} {base + 6 * z:.0f}) scale({sx:.2f} {s:.2f})">{wave(100 * i + c, z, (water, stripe, dark), moving)}</g>')
    if not moving:
        return f'<g transform="translate({x0} 0)">{"".join(one)}</g>'
    # three copies: waves overhang their tile, and the frame is almost as wide as one
    return (f'<g transform="translate({x0} 0)"><g class="swell" style="animation-duration:{3 + i * .55:.2f}s"><g class="run" style="animation-duration:{dur}s">'
            f'<g id="t{i}">{"".join(one)}</g>' + "".join(f'<use href="#t{i}" x="{c * TILE}"/>' for c in (1, 2)[:1 + (i > 1)]) + '</g></g></g>')


def collar(x0, x1, y):
    """Water and foam lapping round the fruit, in the colour of the sea it floats in."""
    rng = random.Random(9); n = 13; up = lambda t: y + 16 * math.sin(math.pi * t)
    lumps = "".join(disc(x0 + (x1 - x0) * i / n + rng.uniform(-4, 4), up(i / n) + rng.uniform(-3, 6), (9 + 7 * math.sin(math.pi * i / n)) * rng.uniform(.75, 1.25)) for i in range(1, n))
    pts = [(x0 + (x1 - x0) * i / 20, up(i / 20)) for i in range(21)]
    return (f'<path d="{path(pts + [(x1, y + 60), (x0, y + 60)])}" fill="{LAYERS[3][4]}"/>'
            f'<path d="{lumps}" fill="{FOAM}" stroke="{INK}" stroke-width="4" paint-order="stroke"/><path d="{lumps}" fill="{FOAM}"/>')


CSS = f"""
    .run   {{ animation: run linear infinite; }}
    .swell {{ animation: swell ease-in-out infinite alternate; }}
    .sp    {{ transform-box: fill-box; transform-origin: 50% 50%; transform: scale(0); animation: spray linear infinite; }}
    .still {{ display: none; }}
    @keyframes run   {{ to {{ transform: translateX(-{TILE}px); }} }}
    @keyframes swell {{ from {{ transform: translateY(5px); }} to {{ transform: translateY(-5px); }} }}
    @keyframes spray {{ 0% {{ transform: scale(0); }} 2% {{ transform: scale(1); }}
      9%  {{ transform: translate(calc(var(--x) * .55),var(--y)); animation-timing-function: ease-in; }}
      20% {{ transform: translate(var(--x),24px) scale(.8); }} 22%, 100% {{ transform: translate(var(--x),30px) scale(0); }} }}"""

if __name__ == "__main__":            # quick look: python sea.py > sea.svg
    print(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 180 860 480" width="1290" height="720"><style>{CSS}</style>'
          f'<rect y="180" width="860" height="480" fill="#e9d5a6"/>' + "".join(layer(i, -60, 660) for i in range(len(LAYERS))) + "</svg>")
