"""Renders the Kumi Kumi no Mi (Weave-Weave Fruit), cel-shaded, into assets/fruit.json.
One plump fruit woven from three twisting strands: front end, back end and databases.
Every strand is carved with devil fruit swirls; the two leaves and the stem spell </>.
Only needed when the fruit changes. Needs numpy and pillow.
  python fruit.py            all frames
  python fruit.py 0 out.png  one frame"""
import base64, io, json, math, multiprocessing as mp, os, sys
import numpy as np
from PIL import Image, ImageFilter

FRAMES, SIZE, SS = 96, 380, 2
ELEV, DIST, VIEW = math.radians(17), 7.0, 1.53     # camera tilt, distance, half-height seen
MID_Y = .22                                        # height the camera looks at
LOBES, TWIST = 6, .95                              # two lobes per strand, how hard they twist
PITCH, GAP = .110, .66                             # spacing of the lines in a swirl, and of the swirls on a lobe

INK = np.array([24, 13, 48.])
BODY = [np.array(c, float) for c in (
    [[104, 26, 92], [160, 44, 128], [208, 78, 164], [246, 156, 210]],      # front end: orchid
    [[58, 32, 120], [98, 58, 196], [139, 92, 246], [186, 156, 255]],       # back end: violet
    [[150, 72, 14], [206, 116, 18], [244, 168, 40], [255, 218, 122]])]     # databases: gold
LEAF = np.array([[28, 66, 52], [47, 104, 72], [84, 148, 92], [156, 200, 122]], float)

# stem is the slash, leaves are the brackets: (from, to, radius from, radius to)
TOP = [((-.14, .74, 0), (.13, 1.54, 0), .10, .07)]
for s in (-1, 1):
    q = [(s * .16, .84, 0), (s * .44, .94, 0), (s * .74, 1.17, 0), (s * .56, 1.38, 0), (s * .30, 1.58, 0)]
    TOP += list(zip(q, q[1:], (.05, .09, .125, .09), (.09, .125, .09, .02)))


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def weave(p):
    """Rough distance to the fruit, which lobe p is on, and p's place on it: across (-1..1) and polar angle."""
    r = np.linalg.norm(p, axis=1) + 1e-6
    al = np.arccos(np.clip(p[:, 1] / r, -1, 1))
    c = (np.arctan2(p[:, 0], p[:, 2]) + TWIST * al) * LOBES / (2 * math.pi)
    k = np.floor(c + .5); u = (c - k) * 2
    wide = np.sin(al) ** .7
    R = .93 - .26 * np.exp(-(al / .42) ** 2) + .10 * np.exp(-((al - 1.25) / .6) ** 2) + .10 * np.exp(-((math.pi - al) / .5) ** 2)
    R = R * (1 - .20 * wide * (1 - np.sqrt(np.maximum(1 - .96 * u * u, 0))))
    return (r - R) * .62, k.astype(int) % LOBES, u, al


def top(p):
    p = p * np.array([1, 1, .5], np.float32)                # leaves are broad seen from the side
    out = np.full(len(p), 9., np.float32)
    for a, b, ra, rb in TOP:
        a, b = np.array(a, np.float32), np.array(b, np.float32); ab = b - a
        h = np.clip((p - a) @ ab / (ab @ ab), 0, 1)
        out = np.minimum(out, np.linalg.norm(p - a - h[:, None] * ab, axis=1) - (ra + (rb - ra) * h))
    return out


def sdf(p):
    return np.minimum(weave(p)[0], top(p))


def carve(p):
    """How deep in a carved line p is (0..1), and how far the skin swells there."""
    _, k, u, al = weave(p)
    lift = .5 * (k % 2) + .30; cell = np.floor(al / GAP - lift)
    mid = (cell + .5 + lift) * GAP; v = al - mid                           # nearest swirl along the lobe
    x = u * math.pi / LOBES * np.sin(al) - TWIST * np.sin(al) * v
    r = np.hypot(x, v); size = .325 * np.sin(np.clip(mid, 0, math.pi)) ** .8
    flip = np.where(cell.astype(int) % 2, 1, -1)
    f = r / PITCH - np.arctan2(v, x * flip) / (2 * math.pi)
    line = (1 - smooth(.019, .036, np.abs(f - np.round(f)) * PITCH)) * (1 - smooth(size - .03, size, r)) * (size > .16)
    return line, smooth(0, .25, 1 - np.abs(u))


def ramp(cols, v):
    out = np.repeat(cols[:1], len(v), 0)
    for c, e in zip(cols[1:], (.16, .46, .84)):
        out += (c - out) * smooth(e - .02, e + .02, v)[:, None]
    return out


def view(f, size=SIZE, ss=SS):
    th = -2 * math.pi * f / FRAMES
    n = size * ss; s = VIEW * 2 / n
    X, Y = np.meshgrid((np.arange(n) + .5 - n / 2) * s, (n / 2 - np.arange(n) - .5) * s)
    d = np.stack([X, Y, np.full_like(X, -DIST)], -1).reshape(-1, 3); d /= np.linalg.norm(d, axis=1, keepdims=True)
    ce, se, ct, st = math.cos(ELEV), math.sin(ELEV), math.cos(th), math.sin(th)
    tilt = np.array([[1, 0, 0], [0, ce, se], [0, -se, ce]]); spin = np.array([[ct, 0, st], [0, 1, 0], [-st, 0, ct]])
    M = (spin @ tilt).astype(np.float32)
    dw = d.astype(np.float32) @ M.T
    cam = M @ np.array([0, 0, DIST], np.float32) + np.array([0, MID_Y, 0], np.float32)
    t = np.full(n * n, DIST - 1.75, np.float32); hit = np.zeros(n * n, bool); live = np.arange(n * n)
    b = d @ np.array([0, 0, -DIST]); live = live[DIST ** 2 - b ** 2 < 1.75 ** 2]
    for _ in range(90):
        v = sdf(cam + dw[live] * t[live, None]); done = v < .002
        hit[live[done]] = True; t[live] += np.where(done, 0, v)
        live = live[~done & (t[live] < DIST + 1.75)]
        if not len(live): break
    h = np.nonzero(hit)[0]; p = cam + dw[h] * t[h, None]; e = .006
    T, k, u, al = weave(p); g = top(p); body = T < g

    def skin(q):                                            # carving only bends the light, so tracing stays cheap
        line, swell = carve(q)
        return np.where(body, weave(q)[0] + .030 * line - .02 * swell, top(q))
    ax = np.eye(3, dtype=np.float32) * e
    N = np.stack([skin(p + a) - skin(p - a) for a in ax], 1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    cn = N @ M                                              # normal in camera space, so the light stays put
    L = np.array([-.52, .68, .52]); L /= np.linalg.norm(L)
    H = L + [0, 0, 1]; H /= np.linalg.norm(H)
    lum = np.clip((cn @ L * .5 + .5) * 1.25 - .28, 0, 1)
    line = carve(p)[0]
    gap = np.abs(T - g)
    seam = smooth(.93, .97, np.abs(u)) * smooth(.10, .3, np.sin(al))
    line = np.maximum(np.maximum(line, seam) * body, 1 - smooth(.02, .05, gap))        # ink where parts meet
    lum *= .55 + .45 * smooth(.03, .20, gap)                            # shade under the leaves
    col = ramp(LEAF, lum)
    for i in range(3): col[body & (k % 3 == i)] = ramp(BODY[i], lum[body & (k % 3 == i)])
    col += (INK - col) * (line * .92)[:, None]
    spec = smooth(.965, .975, cn @ H) * (1 - line)
    col += (np.array([250, 244, 255.]) - col) * (spec * .9 * body)[:, None]
    img = np.zeros((n * n, 4)); img[h, :3] = col; img[h, 3] = 255
    m = Image.fromarray(img[:, 3].reshape(n, n).astype(np.uint8))      # ink outline, both sides of the edge
    big, small = (np.asarray(m.filter(q)).ravel() > 0 for q in (ImageFilter.MaxFilter(7), ImageFilter.MinFilter(7)))
    img[big & ~small] = [*INK, 255]
    img = img.reshape(size, ss, size, ss, 4); a = img[..., 3:]
    rgb = (img[..., :3] * a).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1)
    return Image.fromarray(np.concatenate([rgb, a.mean((1, 3))], -1).round().astype(np.uint8), "RGBA")


def shot(f):
    b = io.BytesIO(); view(f).save(b, "WEBP", quality=64, method=6)
    return base64.b64encode(b.getvalue()).decode()


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) > 2:
        view(int(sys.argv[1])).save(sys.argv[2])
    else:
        with mp.Pool(max(1, mp.cpu_count() - 3)) as p:
            shots = p.map(shot, range(FRAMES), 1)
        os.makedirs("assets", exist_ok=True)
        json.dump(shots, open("assets/fruit.json", "w"))
