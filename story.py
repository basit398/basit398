"""The opening story, told as an anime: a developer sails out, finds the Kumi Kumi no Mi, eats it, fights with what they weave, then weaves the poster.

T holds the beats in seconds. The hero's frames are in assets/hero.json (made in studio/); the ship is drawn in ship.py."""
import json, math, random
from xml.sax.saxutils import escape

import ship
from ship import INK, CREAM, GOLD, p

T = dict(find=1.3, bite=2.5, power=3.8, move=4.7, each=1.25, weave=8.45, cloth=9.1, carve=9.9, end=10.35, birth=11.12)
PAPER = "#f0dfb3"
STRANDS, SHADE = ["#d65bb0", "#7d55e6", "#f2a227"], ["#9c2f7c", "#4f2fae", "#bd6f10"]
HERO = json.load(open("assets/hero.json"))
# Each move: shot, name, page colour, when each frame starts, when it lands (the last landing brings in the title).
MOVES = [("front", "Orbit", "#cf3a26", [0, .08, .16, .24, .29, .34, .41, .49, .57, .66, .76, .88, 1.02], [.24]),
         ("back", "Python", "#8fc3cf", [0, .08, .16, .24, .29, .34, .41, .49, .57, .66, .76, .88, 1.02], [.24]),
         ("data", "Stack", "#f0dfb3", [0, .08, .16, .22, .32, .38, .48, .54, .62, .7, .8, .9, 1.0, 1.1], [.22, .38, .54])]


# ---------------------------------------------------------------- the scenes
def focus(rng, cx, cy, r0, r1, n=90, far=1100):
    out = ""
    for k in range(n):
        a = 2 * math.pi * (k + rng.random()) / n; w = rng.uniform(.004, .02); r = rng.uniform(r0, r1)
        out += "M" + "L".join(f"{cx + q * math.cos(b):.0f} {cy + q * math.sin(b):.0f}" for q, b in ((r, a), (far, a - w), (far, a + w))) + "Z"
    return out


def scene(a, b, body):
    return f'<g class="in" style="animation-delay:{a:.2f}s;animation-duration:{b - a:.2f}s">{body}</g>'


def pop(a, body, cls="punch"):
    return f'<g class="{cls}" style="animation-delay:{a:.2f}s">{body}</g>'


def boat():
    """Goes inside the poster's picture, between the waves, until the page turns."""
    crew = film("deck", 0, T["power"], [0])
    return scene(0, T["power"], f'<g class="sail"><g class="pitch"><g transform="translate(400 520) scale(.86)">{ship.ship(crew)}</g></g></g>')


def film(shot, a, b, starts, loop=0):
    """Plays a shot from a to b seconds, one image per frame. The last `loop` frames repeat until the end."""
    n = len(HERO[shot]); times = [(t, i) for i, t in enumerate(starts)]
    if loop:
        step = starts[-1] - starts[-2]; t, i = starts[-1] + step, n - loop
        while a + t < b - .01:
            times.append((t, i)); t += step; i = i + 1 if i + 1 < n else n - loop
    ends = [t for t, _ in times[1:]] + [b - a]; plays = {}
    for (t, i), e in zip(times, ends):
        if a + t < b: plays.setdefault(i, []).append((a + t, min(a + e, b)))
    out = ""
    for i, spans in plays.items():
        img, x, y, w, h = HERO[shot][i]
        out += (f'<image x="{x}" y="{y}" width="{w}" height="{h}" class="in" style="animation-delay:{",".join(f"{s:.3f}s" for s, _ in spans)};'
                f'animation-duration:{",".join(f"{e - s:.3f}s" for s, e in spans)};animation-name:{",".join(["scene"] * len(spans))}" href="data:image/webp;base64,{img}"/>')
    return out


def cloth():
    """Ribbons race in from the edges and weave a cloth over the page. A devil fruit swirl is carved into it, and the cloth
    winds up along the swirl into a ball around (430, 400), where the poster's fruit bursts out of it."""
    nx, ny = 8, 11; w, h = 860 / nx, 1200 / ny; t = T["cloth"]; over = lambda i, j: (i + j) % 2       # over: the upright ribbon is on top
    def cell(i, j, up):                       # drawn upright, turned for the ribbons that run across
        c = (i if up else j) % 3; a, b = (w, h) if up else (h, w)
        at = f"translate({i * w:.1f} {j * h:.1f})" + ("" if up else f" matrix(0 1 1 0 0 0)")
        return (f'<g transform="{at}"><path fill="{STRANDS[c]}" d="M0 0H{a:.1f}V{b:.1f}H0Z"/><path fill="{SHADE[c]}" d="M0 0H{a:.1f}V9Q{a / 2:.0f} 30 0 9ZM0 {b:.1f}H{a:.1f}V{b - 9:.1f}Q{a / 2:.0f} {b - 30:.0f} 0 {b - 9:.1f}Z"/>'
                f'<path fill="none" stroke="{SHADE[c]}" stroke-width="3" stroke-linecap="round" d="M{a * .28:.0f} 30V{b - 30:.0f}M{a * .5:.0f} 36V{b - 36:.0f}M{a * .72:.0f} 30V{b - 30:.0f}"/>'
                f'<path fill="none" stroke="{INK}" stroke-width="6" d="M0 0V{b:.1f}M{a:.1f} 0V{b:.1f}"/></g>')
    def run(k, body, x, y, a):
        return f'<g class="shoot" style="--x:{x}px;--y:{y}px;animation-delay:{a + .028 * k:.3f}s">{body}</g>'
    warp = "".join(run(k, "".join(cell(i, j, 1) for j in range(ny)), 0, -1230 if i % 2 else 1230, t) for k, i in enumerate((3, 4, 2, 5, 1, 6, 0, 7)))
    weft = "".join(run(j, "".join(cell(i, j, 0) for i in range(nx)), -890 if j % 2 else 890, 0, t + .22) for j in range(ny))
    holes = "".join(f"M{i * w:.1f} {j * h:.1f}h{w:.1f}v{h:.1f}h{-w:.1f}Z" for i in range(nx) for j in range(ny) if not over(i, j))
    far = lambda x, y: math.hypot(x - 430, y - 400) / 910                                   # the corners wind in first
    order = sorted(((i, j) for i in range(nx) for j in range(ny)), key=lambda q: -far((q[0] + .5) * w, (q[1] + .5) * h))
    tiles = "".join(f'<g class="wind" style="animation-delay:{T["end"] + .16 * (1 - far((i + .5) * w, (j + .5) * h)):.3f}s">{cell(i, j, over(i, j))}</g>' for i, j in order)
    curl = "M430 400L" + "L".join(f"{430 + 1.5 * q * q * math.cos(q):.0f} {400 + 1.5 * q * q * math.sin(q):.0f}" for q in (.075 * k for k in range(1, 330)))
    swirl = "".join(f'<path class="carve" pathLength="1" d="{curl}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>' for c, sw in ((CREAM, 46), (INK, 32)))
    star = "M" + "L".join(f"{q * math.cos(k * math.pi / 13):.0f} {q * math.sin(k * math.pi / 13):.0f}" for k in range(26) for q in [(250 + 60 * (k % 3)) if k % 2 else 165]) + "Z"
    big = lambda body: f'<g transform="translate(-26 -36) scale(1.06)">{body}</g>'                     # spare cloth past the edges, for the jolt
    return (f'<defs><clipPath id="weft"><path d="{holes}"/></clipPath></defs>'
            + scene(t, T["carve"], big(warp + f'<g clip-path="url(#weft)">{weft}</g>'))
            + scene(T["carve"], T["birth"] + .06, f'<g class="jolt" style="animation-delay:{T["carve"] + .3:.2f}s">{big(tiles)}<g class="wind" style="animation-delay:{T["end"]}s">{swirl}</g></g>')
            + scene(T["birth"] - .03, T["birth"] + .13, f'<g transform="translate(430 400)"><g class="star">{p(star, CREAM, 9)}</g></g>'))


def intro(skills):
    rng = random.Random(8); out = []
    text = lambda x, y, size, body, extra="": f'<text class="ul" x="{x}" y="{y}" font-size="{size}" text-anchor="middle" {extra}>{body}</text>'
    G = lambda tf, body: f'<g transform="{tf}">{body}</g>'

    # page one: three panels. The top one is a window onto the poster's own sea.
    out.append(scene(0, T["power"], f'<path fill="{PAPER}" fill-rule="evenodd" d="M0 0H860V1200H0ZM50 196H810V620H50Z"/>' + p("M50 196H810V620H50Z", w=8)))
    out.append(scene(0, T["bite"], pop(.2, text(430, 130, 45, "A developer set out to sea"), "say")))
    out.append(scene(T["bite"], T["power"], pop(T["bite"], text(430, 130, 43, "and ate the Kumi Kumi no Mi"), "say")))
    left, right = "M50 662H478L408 1150H50Z", "M508 662H810V1150H438Z"
    stars = "".join(f"M{x} {y - r}Q{x} {y} {x + r} {y}Q{x} {y} {x} {y + r}Q{x} {y} {x - r} {y}Q{x} {y} {x} {y - r}Z" for x, y, r in ((92, 742, 26), (425, 722, 30), (84, 930, 20), (404, 900, 24)))
    def panel(t, side, clip, shape, back, art):
        return scene(t, T["power"], pop(t, f'<g clip-path="url(#{clip})">{back}<g class="push" style="animation-delay:{t}s">{art}</g></g>' + p(shape, w=8), side))
    a = T["find"]
    out.append(panel(a, "fromleft", "pl", left, p(left, "#8fc3cf") + p("M50 1010Q160 960 250 1000T480 990V1150H50Z", "#5f8db5") + f'<g class="wink">{p(stars, CREAM)}</g>',
                     G("translate(6 676) scale(.52)", film("find", a, T["power"], [.2 + .083 * k for k in range(9)], 3))))
    a = T["bite"]
    crumbs = "".join(f'<circle class="plop" style="--x:{rng.uniform(-170, 170):.0f}px;--y:{rng.uniform(-150, -30):.0f}px;animation-delay:{a + .4:.2f}s;animation-duration:.8s" cx="{rng.uniform(600, 680):.0f}" cy="970" r="{rng.uniform(5, 11):.0f}" fill="{STRANDS[k % 3]}" stroke="{INK}" stroke-width="3"/>' for k in range(14))
    out.append(panel(a, "fromright", "pr", right, p(right, "#f2a227") + p(focus(rng, 640, 880, 190, 250, 60, 700), INK),
                     G("translate(420 706) scale(.52)", film("chomp", a, T["power"], [0, .1, .2, .3, .4, .5, .6, .7], 4)) + crumbs
                     + pop(a + .4, G("rotate(-6 640 742)", text(664, 728, 48, "CHOMP!", f"""stroke="{CREAM}" stroke-width="14" stroke-linejoin="round" paint-order="stroke" """)))))

    # the fruit takes hold: three strands spiral out behind a shout, and ropes whip loose
    arms = ""
    for k in range(6):
        side = lambda s: [(430 + 1190 * i / 24 * math.cos(k * math.pi / 3 + 2.6 * i / 24 + s), 560 + 1190 * i / 24 * math.sin(k * math.pi / 3 + 2.6 * i / 24 + s)) for i in range(25)]
        arms += p("M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in side(0) + side(math.pi / 3)[::-1]) + "Z", ("#8a2470", "#43278f", "#b56a0c")[k % 3])
    t = T["power"]
    out.append(scene(t, T["move"], f'<rect width="860" height="1200" fill="{INK}"/><g class="whirl">{arms}</g>{p(focus(rng, 430, 560, 520, 640, 70), INK)}'
                     f'<g class="shake">{film("power", t, T["move"], [.083 * k for k in range(12)])}</g>'))

    # three moves, one per skill: rings that orbit, a woven python, and a stack of coils
    big = lambda x, y, size, body, extra="": f'<text class="ul" style="fill:{CREAM}" x="{x}" y="{y}" font-size="{size}" text-anchor="middle" stroke="{INK}" stroke-width="{size * .14:.0f}" stroke-linejoin="round" paint-order="stroke" {extra}>{body}</text>'
    for i, ((name, tools, _), (shot, move, colour, starts, lands)) in enumerate(zip(skills, MOVES)):
        a = T["move"] + i * T["each"]; b = a + T["each"]; hit = a + lands[0]; last = a + lands[-1]
        wind = "".join(f"M{x + 210:.0f} -600l{w:.0f} 0L{x - 630 + w * .3:.0f} 1800Z" for x, w in ((rng.uniform(0, 1300), rng.uniform(4, 34)) for _ in range(26)))
        jolts = lambda body: body if not lands else f'<g class="jolt" style="animation-delay:{",".join(f"{a + t:.2f}s" for t in lands)};animation-duration:{",".join([".15s"] * len(lands))};animation-name:{",".join(["jolt"] * len(lands))}">{body}</g>'
        out.append(scene(a, b, f'<rect width="860" height="1200" fill="{colour}"/>') + scene(a, hit, f'<g class="rush">{p(wind, "#1a1026", extra=""" opacity=".25" """)}</g>')
                   + scene(hit, b, f'<g class="burst" style="transform-origin:430px 720px">{p(focus(rng, 430, 720, 500, 640, 80, 1500), INK)}</g>')
                   + "".join(scene(a + t, a + t + .045, f'<rect width="860" height="1200" fill="{CREAM}"/>') for t in lands)
                   + scene(a, b, jolts(film(shot, a, b, starts)))
                   + scene(last, b, pop(last, big(430, 170, 112, name, 'textLength="740" lengthAdjust="spacingAndGlyphs"') + f'<text style="fill:{CREAM}" x="430" y="234" font-size="42" text-anchor="middle" stroke="{INK}" stroke-width="9" stroke-linejoin="round" paint-order="stroke">{escape(tools)}</text>')
                           + pop(last + .1, G("rotate(-3 430 1130)", big(430, 1140, 58, f"Kumi Kumi no {move}!")))))

    # the last move: pull every thread at once
    w = T["weave"]
    out.append(scene(w, T["carve"], f'<rect width="860" height="1200" fill="#1a2238"/><g class="burst" style="transform-origin:430px 560px">{p(focus(rng, 430, 560, 470, 620, 80), STRANDS[2])}</g>'
                     f'<g class="jolt" style="animation-delay:{w + .3:.2f}s">{film("weave", w, T["carve"], [0, .07, .14, .22, .29, .35, .43, .52, .62, .74])}</g>' + pop(w + .3, big(430, 1130, 50, "and wove it all into one"))))
    out.append(cloth())
    return f'<defs><clipPath id="pl"><path d="{left}"/></clipPath><clipPath id="pr"><path d="{right}"/></clipPath></defs>' + "".join(out)


turns = lambda d: math.ceil(T["end"] / d)      # story loops stop with the story, so the poster runs light
CSS = f"""
    /* the story: scenes are hidden until their beat, so nothing shows if animations are off */
    .in     {{ visibility: hidden; animation: scene linear; }}
    .rest   {{ animation: away {T["end"] - .1 - T["power"]:.2f}s {T["power"]}s linear; }}   /* the poster rests while it is covered */
    .sunup  {{ animation: sunup 2.2s cubic-bezier(.2,.7,.3,1) both; }}
    .sail   {{ animation: sail 2.2s cubic-bezier(.2,.6,.3,1) both; }}
    .pitch  {{ transform-origin: 400px 520px; animation: pitch 1.5s ease-in-out {turns(1.5)} alternate; }}
    .puff   {{ animation: puff .9s ease-in-out {turns(.9)} alternate; }}
    .say    {{ animation: say .5s cubic-bezier(.16,1,.3,1) both; }}
    .fromleft  {{ animation: fromleft .4s cubic-bezier(.2,1.25,.4,1) both; }}
    .fromright {{ animation: fromright .4s cubic-bezier(.2,1.25,.4,1) both; }}
    .push   {{ transform-box: fill-box; transform-origin: 50% 40%; animation: push 2.6s linear both; }}
    .wink   {{ animation: wink .35s steps(2,jump-none) {turns(.35)} alternate; }}
    .punch  {{ transform-box: fill-box; transform-origin: 50% 50%; animation: punch .2s cubic-bezier(.2,.9,.3,1) both; }}
    .jolt   {{ animation: jolt .22s linear; }}
    .rush   {{ animation: rush .3s linear {turns(.3)}; }}
    .shake  {{ animation: shake .09s linear {turns(.09)} alternate; }}
    .whirl  {{ transform-origin: 430px 560px; animation: whirl 2s linear {turns(2)}; }}
    .burst  {{ transform-origin: 430px 600px; animation: burst .16s steps(2,jump-none) {turns(.16)} alternate; }}
    .flap3  {{ animation: flap .4s ease-in-out {turns(.4)} alternate; }}
    .lap    {{ animation: lap .3s {T["birth"] + .7:.2f}s both; }}
    .plop   {{ opacity: 0; animation: plop .95s {T["birth"] + .7:.2f}s linear; }}
    .shoot  {{ animation: shoot .3s cubic-bezier(.15,.8,.3,1) both; }}
    .wind   {{ transform-origin: 430px 400px; animation: wind .62s cubic-bezier(.55,0,.75,.55) both; }}
    .carve  {{ stroke-dasharray: 1 2; animation: carve .4s {T["carve"]}s cubic-bezier(.4,0,.7,1) both; }}
    /* the ball of cloth bursts open as the fruit, which falls into the poster's sea */
    .drop   {{ transform-origin: 430px 400px; animation: drop .75s {T["birth"]:.2f}s both; }}
    .star   {{ animation: star .16s {T["birth"] - .03:.2f}s cubic-bezier(.1,.8,.3,1) both; }}
    @keyframes star  {{ from {{ transform: scale(.4); }} }}
    @keyframes wind  {{ to {{ transform: rotate(-400deg) scale(.17); }} }}
    @keyframes carve {{ from {{ stroke-dashoffset: 1; }} }}
    @keyframes drop  {{ from {{ visibility: hidden; transform: rotate(-160deg) scale(.55); animation-timing-function: cubic-bezier(.1,.8,.3,1); }} 50% {{ transform: translateY(-14px) scale(1.1); animation-timing-function: cubic-bezier(.6,0,.9,.6); }} }}
    @keyframes shoot {{ from {{ transform: translate(var(--x),var(--y)); }} }}
    @keyframes scene {{ from, to {{ visibility: visible; }} }}
    @keyframes away  {{ from, to {{ visibility: hidden; }} }}
    @keyframes sunup {{ from {{ transform: translateY(270px); }} }}
    @keyframes sail  {{ from {{ transform: translateX(-700px); }} }}
    @keyframes pitch {{ from {{ transform: translateY(8px) rotate(4deg); }} to {{ transform: translateY(-8px) rotate(-5deg); }} }}
    @keyframes puff  {{ from {{ transform: scaleX(.95); }} to {{ transform: scaleX(1.05); }} }}
    @keyframes say   {{ from {{ opacity: 0; transform: translateY(18px); }} }}
    @keyframes fromleft  {{ from {{ transform: translateX(-520px); }} }}
    @keyframes fromright {{ from {{ transform: translateX(460px); }} }}
    @keyframes push  {{ to {{ transform: scale(1.09); }} }}
    @keyframes wink  {{ from {{ opacity: 1; }} to {{ opacity: .35; }} }}
    @keyframes punch {{ from {{ transform: scale(1.14); }} }}
    @keyframes jolt  {{ 20% {{ transform: translate(16px,-14px); }} 45% {{ transform: translate(-11px,9px); }} 70% {{ transform: translate(6px,-4px); }} }}
    @keyframes rush  {{ from {{ transform: translate(70px,-200px) scale(1.4); }} to {{ transform: translate(-70px,200px) scale(1.4); }} }}
    @keyframes shake {{ from {{ transform: translate(-5px,4px); }} to {{ transform: translate(5px,-4px); }} }}
    @keyframes whirl {{ to {{ transform: rotate(-360deg); }} }}
    @keyframes burst {{ from {{ transform: none; }} to {{ transform: rotate(2deg) scale(1.04); }} }}
    @keyframes lap   {{ from {{ opacity: 0; }} }}
    @keyframes plop  {{ 0% {{ opacity: 1; transform: none; }} 45% {{ transform: translate(calc(var(--x) * .6),var(--y)); animation-timing-function: ease-in; }} 95% {{ opacity: 1; }} 100% {{ opacity: 0; transform: translate(var(--x),40px); }} }}"""
