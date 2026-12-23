"""The ship of the opening story."""
import math

INK, CREAM, RED, GOLD = "#20151a", "#f6eed8", "#cf3a26", "#f2b632"
SHIRT, SHIRT2 = "#f7efd9", "#d3c19a"


def p(d, fill="none", w=0, stroke=INK, extra=""):
    return f'<path d="{d}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{w}"' if w else ' stroke="none"') + f"{extra}/>"


def sail(x, y, w, h, belly):
    """A square sail full of wind, striped, hanging from its yard; (x, y) is the middle of the yard."""
    L = lambda t: x - w / 2 + belly * 1.0 * math.sin(math.pi * t) - 6 * t; R = lambda t: x + w / 2 + belly * 1.5 * math.sin(math.pi * t) + 4 * t
    ts = [i / 8 for i in range(9)]; Y = lambda t: y + h * t; at = lambda u, t: L(t) + (R(t) - L(t)) * u
    edge = "M" + "L".join(f"{L(t):.0f} {Y(t):.0f}" for t in ts) + f"Q{x + belly * .4:.0f} {y + h * .86:.0f} {R(1):.0f} {Y(1):.0f}" + "".join(f"L{R(t):.0f} {Y(t):.0f}" for t in ts[::-1]) + "Z"
    strip = lambda u0, u1: "M" + "L".join(f"{at(u0, t):.0f} {Y(t) - 10 * t * math.sin(math.pi * u0):.0f}" for t in ts) + "L" + "L".join(f"{at(u1, t):.0f} {Y(t) - 10 * t * math.sin(math.pi * u1):.0f}" for t in ts[::-1]) + "Z"
    return (p(edge, SHIRT, 5) + p(strip(.0, .14) + strip(.86, 1), RED) + p(strip(.14, .24), SHIRT2) + p(edge, w=5)
            + p(f"M{x - w / 2 - 14} {y}H{x + w / 2 + 14}", w=13) + p(f"M{x - w / 2 - 12} {y}H{x + w / 2 + 12}", w=5, stroke="#a9713f"))


def ship(crew):
    """A two-master heading right, waterline at y 0. The figurehead is a rubber duck, every developer's best listener. crew: the hero, 860 x 1200."""
    wood, dark, plank = "#a4683a", "#7a4526", "#5e3219"
    mast = lambda x, y0, y1, w=15: p(f"M{x} {y0}V{y1}", w=w + 8) + p(f"M{x} {y0}V{y1}", w=w, stroke=wood) + p(f"M{x - w * .28:.0f} {y0}V{y1}", w=w * .4, stroke=dark)
    pennant = lambda x, y: f'<g class="flap3" style="transform-origin:{x}px {y}px">' + p(f"M{x} {y - 10}C{x - 26} {y - 22} {x - 44} {y + 4} {x - 82} {y - 8}C{x - 56} {y + 10} {x - 30} {y + 4} {x} {y + 12}Z", RED, 4) + "</g>"
    rig = p("M-20-338L-216-96M-20-338L132-286M132-286L292-92M-20-200L-120-82M132-190L196-76", w=2.5)
    hull = "M-262-112L-150-112L-146-62Q0-30 150-64L236-102Q250-60 214-10Q190 44 130 66H-170Q-236 40-250-20Z"
    planks = p("M-252-34Q-20 14 232-46M-240 4Q-20 46 206 0M-210 38Q-20 66 168 38", w=3.5, stroke=plank)
    ports = "".join(p(f"M{x} {y}h24v22h-24Z", INK, 4, GOLD) for x, y in ((-112, -22), (-52, -14), (8, -14), (68, -22)))
    cabin = (p("M-268-172H-152V-104H-262Z", wood, 5) + p("M-280-172Q-212-206-142-172V-160H-280Z", RED, 5) + p("M-244-146h28v26h-28ZM-200-146h28v26h-28Z", "#ffd873", 4)
             + p("M-230-146V-120M-186-146V-120", w=3))
    rail = p("M-150-88Q0-56 150-90L238-128", w=13) + p("M-150-88Q0-56 150-90L238-128", w=6, stroke=GOLD) + p("M-120-80V-58M-80-74V-52M-40-70V-48M0-68V-46M40-70V-48M80-75V-52M120-82V-58M160-94V-68M200-112V-88", w=5)
    duck = (p("M232-116Q262-142 286-128Q306-92 270-76Q242-70 226-92Z", GOLD, 5) + p("M262-128Q248-176 288-180Q324-176 318-142Q306-116 274-120Z", GOLD, 5)
            + p("M314-160Q342-160 344-148Q332-136 312-142Z", "#e8762c", 4.5) + p("M261-158Q288-174 319-160L320-150Q290-164 260-147Z", RED, 3) + p("M262-154L236-166L242-150L232-140L260-146Z", RED, 3)
            + f'<circle cx="299" cy="-147" r="5" fill="{INK}"/>' + p("M244-104Q262-90 278-106", w=4))
    nest = p("M-46-296H6L0-270H-40Z", dark, 5)
    return f"""<g stroke-linejoin="round" stroke-linecap="round">{p("M236-104L356-168", w=16)}{p("M236-104L356-168", w=8, stroke=wood)}{rig}
      {mast(-20, -60, -352)}{mast(132, -70, -300)}{pennant(-20, -346)}{pennant(132, -294)}{nest}
      <g class="puff" style="transform-origin:132px -272px">{sail(132, -266, 118, 120, 16)}</g>
      <g class="puff" style="transform-origin:-20px -260px">{sail(-20, -262, 178, 166, 24)}<use href="#jr" transform="translate(12 -178) scale(.6)"/></g>
      {cabin}<g transform="translate(136 -222) scale(.125)">{crew}</g>
      {p(hull, wood, 6)}{p("M-250-20Q-20 28 226-28Q208 30 130 66H-170Q-236 40-250-20Z", dark)}{planks}{ports}{rail}{duck}{p(hull, w=6)}</g>"""
