"""
ASCII Christmas Tree: an animated, rotating 3D tree drawn with text characters.

The tree is a cloud of ~115k 3D points (needles, trunk, garland, baubles, lights,
presents). Every frame the points are rotated, projected onto an 88 x 74 grid of
cells, z-buffered, and each cell gets a glyph chosen by brightness.

The message at the bottom ("WESOŁYCH ŚWIĄT" + current year) appears letter by letter
while the tree grows. Change its text in the MESSAGE line below.

Requirements:  python -m pip install pygame numpy
               (if pygame will not install on a very new Python, use: python -m pip install pygame-ce numpy)
Run:           python christmas_tree.py     -> opens a separate window
Keys:          Space pause · R restart · S screenshot · Esc quit

Optional:      python christmas_tree.py --shots 3.7,8.7,16.7   (saves PNGs at those times, no window)
"""

import sys
import os
import math
import datetime
import numpy as np

if "--shots" in sys.argv:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame

TAU = 2 * math.pi

# ----------------------------------------------------------------------------
# scene geometry
# ----------------------------------------------------------------------------
GROUND = 0.0
Y0, Y1 = 0.30, 3.25            # lowest whorl / tip of the tree
R_BASE = 1.3                   # radius of the lowest whorl

# timeline (seconds)
T_GROW = (0.9, 6.2)            # trunk then needles, bottom -> top
T_GARLAND = (5.6, 8.6)
T_BALLS = (6.2, 8.8)
T_LIGHTS = (8.3, 10.8)
T_GIFTS = (9.6, 11.0)
T_STAR = 11.2
T_MSG = (0.9, 11.6)             # first letter .. last letter of the message
SPIN = math.radians(17.77)     # rad / s  ->  one full turn per loop
LOOP = TAU / SPIN              # ~20.26 s

# colours (0..1)
WHITE = (1.0, 1.0, 1.0)
RED = (0.92, 0.12, 0.12)
GOLD = (1.0, 0.78, 0.25)
BAUBLE_GOLD = (1.0, 0.70, 0.18)
WARM = (1.0, 0.84, 0.42)
GREEN_BOX = (0.15, 0.70, 0.30)
BLUE_BOX = (0.15, 0.32, 0.95)
SILVER = (0.85, 0.88, 0.95)

# particle kinds
NEEDLE, TRUNK, TINSEL, BALL, LIGHT, GIFT = range(6)

YEAR = datetime.date.today().year
MESSAGE = f"WESOŁYCH ŚWIĄT {YEAR}"      # change the text here
MSG_N = len(MESSAGE.replace(" ", ""))
MSG_PX = 30                                  # letter size (px)
MSG_ADV = min(26, 760 / len(MESSAGE))        # letter spacing (px)
MSG_X0 = (88 * 9 - len(MESSAGE) * MSG_ADV) / 2 + MSG_ADV / 2
MSG_Y = (74 - 9.5) * 14

# ----------------------------------------------------------------------------
# helpers
# ----------------------------------------------------------------------------

def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def envelope(y):
    """Radius of the tree silhouette at height y (slightly concave cone)."""
    u = np.clip((np.asarray(y, float) - Y0) / (Y1 - Y0), 0, 1)
    return R_BASE * (1 - u) ** 0.92 * (1 + 0.08 * np.sin(u * math.pi))


def fib_sphere(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def grow_time(y):
    return T_GROW[0] + (T_GROW[1] - T_GROW[0]) * np.clip((y - GROUND) / (Y1 - GROUND), 0, 1)


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Parts:
    """Accumulates particles; finalised into flat numpy arrays."""

    def __init__(self):
        self.chunks = []

    def add(self, p, nrm, col, kind=NEEDLE, t0=0.0, base=1.0, phase=0.0, centre=None, pop=False):
        p = np.atleast_2d(np.asarray(p, float))
        n = len(p)
        nrm = unit(np.broadcast_to(np.asarray(nrm, float), (n, 3)).copy())
        col = np.broadcast_to(np.asarray(col, float), (n, 3)).copy()
        bc = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy()
        centre = p.copy() if centre is None else np.broadcast_to(np.asarray(centre, float), (n, 3)).copy()
        self.chunks.append(dict(p=p, n=nrm, c=col, k=bc(kind), t0=bc(t0), base=bc(base),
                                ph=bc(phase), ctr=centre, pop=bc(1.0 if pop else 0.0)))

    def done(self):
        out = {k: np.concatenate([c[k] for c in self.chunks]) for k in self.chunks[0]}
        for key in out:
            out[key] = out[key].astype(np.float32)
        out["k"] = out["k"].astype(np.int8)
        out["pop"] = out["pop"] > 0
        return out


# ----------------------------------------------------------------------------
# build the tree
# ----------------------------------------------------------------------------

def build():
    rng = np.random.default_rng(7)
    q = Parts()
    tips = []

    # needles: whorls of drooping branches, denser and longer at the bottom
    for i, y in enumerate(np.linspace(Y0 + 0.02, Y1 - 0.06, 24)):
        u = (y - Y0) / (Y1 - Y0)
        R = envelope(y) + 0.05
        nb = int(6 + 12 * (1 - u))
        for b in range(nb):
            a = TAU * (b + 0.5 * rng.random()) / nb + i * 0.77
            L = R * rng.uniform(0.85, 1.08)
            n = int(25 + 270 * L)
            s = rng.random(n) ** 0.65                         # 0 trunk .. 1 tip
            d = np.array([np.cos(a), 0, np.sin(a)])
            side = np.array([-np.sin(a), 0, np.cos(a)])
            spread = (0.025 + 0.09 * s) * rng.normal(0, 1, n)
            sl = s * L
            p = d * sl[:, None] + side * spread[:, None]
            p[:, 1] = y + 0.06 * sl - 0.20 * sl ** 2 + 0.012 * rng.normal(0, 1, n)
            nrm = unit(d * 0.75 + np.array([0, 0.55, 0]) + 0.3 * rng.normal(0, 1, (n, 3)))
            ao = (0.30 + 0.70 * s ** 1.3) * rng.uniform(0.75, 1.1, n)
            snow = (s > 0.5) & (rng.random(n) < 0.06 * s) & (nrm[:, 1] > 0.5)
            green = np.array([0.10, 0.55, 0.20]) + np.array([0.10, 0.30, 0.10]) * rng.random(n)[:, None]
            q.add(p, nrm, np.where(snow[:, None], WHITE, green), NEEDLE,
                  grow_time(y) + 0.45 * s, base=np.where(snow, 1.0, ao))
            tl = 0.93 * L
            tips.append(d * tl + [0, y + 0.06 * tl - 0.20 * tl ** 2, 0])

    # dark inner cone so nothing shows through the branches
    m = 14000
    y = Y0 + (Y1 - 0.1 - Y0) * rng.random(m)
    phi = rng.random(m) * TAU
    out = np.stack([np.cos(phi), np.full(m, 0.3), np.sin(phi)], 1)
    r = 0.78 * envelope(y)
    q.add(np.stack([np.cos(phi) * r, y, np.sin(phi) * r], 1), out, (0.10, 0.42, 0.16), NEEDLE,
          grow_time(y) + 0.2, base=0.75)

    # trunk
    m = 1500
    y, phi = GROUND + rng.random(m) * (Y0 + 0.1 - GROUND), rng.random(m) * TAU
    n = np.stack([np.cos(phi), np.zeros(m), np.sin(phi)], 1)
    bark = 0.75 + 0.25 * np.sign(np.sin(phi * 30 + y * 5))
    q.add(n * 0.08 + np.stack([np.zeros(m), y, np.zeros(m)], 1), n,
          np.array([0.42, 0.26, 0.14]) * bark[:, None], TRUNK, grow_time(y))

    # tinsel garland: a gold spiral drooping in swags between hanging points
    u = np.linspace(0, 1, 2600)
    turns = 3.6
    yg = Y0 + 0.15 + (Y1 - Y0 - 0.45) * u
    ag = TAU * turns * u + 0.9
    swag = -0.07 * np.abs(np.sin(ag * 2.5))
    rg = envelope(yg) + 0.07
    line = np.stack([np.cos(ag) * rg, yg + swag, np.sin(ag) * rg], 1)
    for _ in range(4):
        nrm = np.stack([np.cos(ag), np.full_like(u, 0.3), np.sin(ag)], 1) + 0.6 * rng.normal(0, 1, line.shape)
        q.add(line + 0.016 * rng.normal(0, 1, line.shape), nrm, GOLD, TINSEL,
              T_GARLAND[0] + u * (T_GARLAND[1] - T_GARLAND[0]), phase=rng.random(len(u)))

    # baubles: mostly red, some gold
    sphere = fib_sphere(160)
    for k in range(34):
        u = (k + rng.random()) / 34
        y = Y0 + 0.08 + u * (Y1 - Y0 - 0.38)
        a = k * 2.39996 + rng.random() * 0.4
        c = np.array([np.cos(a), 0, np.sin(a)]) * envelope(y) + [0, y - 0.03, 0]
        rad = 0.058 + 0.032 * (1 - u)
        col = RED if k % 2 == 0 else BAUBLE_GOLD
        q.add(c + sphere * rad, sphere, col, BALL, T_BALLS[0] + rng.random() * (T_BALLS[1] - T_BALLS[0]),
              centre=c, pop=True)

    # fairy lights on the branch tips
    tips = np.array(tips)
    pick = rng.choice(len(tips), min(170, len(tips)), replace=False)
    bulb = fib_sphere(16)
    light_t0 = T_LIGHTS[0] + rng.random(len(pick)) * (T_LIGHTS[1] - T_LIGHTS[0])
    for c, t0 in zip(tips[pick], light_t0):
        col = WARM if rng.random() < 0.8 else (1.0, 0.95, 0.85)
        q.add(c + bulb * 0.012, bulb, col, LIGHT, t0, centre=c, phase=rng.random(), pop=True)

    # presents: boxes with a crossed ribbon and a bow
    #          angle, dist, w,    h,    d,    rot, body,      ribbon
    gifts = [(0.3, 1.70, 0.34, 0.32, 0.32, 0.4, RED, GOLD),
             (1.5, 1.80, 0.28, 0.36, 0.28, 0.9, WHITE, RED),
             (2.6, 1.68, 0.38, 0.24, 0.30, 1.0, GOLD, RED),
             (3.7, 1.80, 0.28, 0.36, 0.28, 0.3, BLUE_BOX, GOLD),
             (4.7, 1.72, 0.34, 0.30, 0.34, 0.1, RED, GOLD),
             (5.6, 1.85, 0.26, 0.32, 0.26, 0.7, GREEN_BOX, RED)]
    loop = fib_sphere(80)
    for g, (a, dist, w, h, d, rot, body, rib) in enumerate(gifts):
        areas = np.array([w * d, h * d, h * d, h * w, h * w])
        m = int(5000 * areas.sum())
        face = rng.choice(5, m, p=areas / areas.sum())
        fa, fb = rng.random(m) - 0.5, rng.random(m) - 0.5
        lx = np.select([face == 0, face == 1, face == 2], [fa * w, np.full(m, w / 2), np.full(m, -w / 2)], fa * w)
        ly = np.where(face == 0, h, (fb + 0.5) * h)
        lz = np.select([face == 0, face <= 2, face == 3], [fb * d, fa * d, np.full(m, d / 2)], np.full(m, -d / 2))
        nl = np.array([[0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1.0]])[face]
        ribbon = (np.abs(lx) < 0.022) | (np.abs(lz) < 0.022)
        col = np.where(ribbon[:, None], rib, body)
        # bow: two small loops on top
        bow = np.concatenate([loop * [0.05, 0.03, 0.025] + [sx * 0.045, h + 0.025, 0] for sx in (-1, 1)])
        bown = np.concatenate([loop, loop])
        P = np.concatenate([np.stack([lx, ly, lz], 1), bow])
        N = np.concatenate([nl, bown])
        C = np.concatenate([col, np.broadcast_to(rib, (len(bow), 3))])
        cr, sr = math.cos(rot), math.sin(rot)
        Rm = np.array([[cr, 0, -sr], [0, 1, 0], [sr, 0, cr]])
        centre = np.array([math.cos(a) * dist, GROUND, math.sin(a) * dist])
        t0 = T_GIFTS[0] + (T_GIFTS[1] - T_GIFTS[0]) * g / (len(gifts) - 1)
        gb = np.concatenate([rng.uniform(0.55, 1.15, m), np.ones(len(bow))])
        q.add(P @ Rm.T + centre, N @ Rm.T, C, GIFT, t0, base=gb, centre=centre + [0, h / 2, 0], pop=True)

    return q.done()


# ----------------------------------------------------------------------------
# frame composition (char + colour grids)
# ----------------------------------------------------------------------------

RAMP_NEEDLE = " .-~=\"^*vxo%&X#8WM"
RAMP_TINSEL = " .-~==+*#@"
RAMP_BALL = " .:%&#@@@"
RAMP_GIFT = " .-=xX%#8@"
RAMP_TRUNK = " .:|!I#H#"
RAMPS = [RAMP_NEEDLE, RAMP_TRUNK, RAMP_TINSEL, RAMP_BALL, "  .*##@@", RAMP_GIFT]
RAMP_IDX = [np.array([ord(c) for c in r]) for r in RAMPS]
LIGHT_DIR = unit(np.array([-0.45, 0.65, -0.62]))
DEPTH_BIAS = np.array([0.0, 0.0, 0.035, 0.02, 0.07, 0.0])


class Scene:
    def __init__(self, cols, rows, cw, ch):
        self.cols, self.rows, self.cw, self.ch = cols, rows, cw, ch
        self.W, self.H = cols * cw, rows * ch
        self.P = build()
        self.cam_d, self.cam_y = 7.0, 1.165
        self.horizon = 0.53 * self.H
        self.focal = 1262.0 * self.H / 1036
        rng = np.random.default_rng(3)
        # falling snow
        n = 700
        self.fx = rng.random(n) * cols
        self.fy = rng.random(n) * rows
        self.fv = rng.uniform(2.0, 6.5, n)                # rows / s
        self.fs = rng.random(n) * TAU
        self.fb = rng.uniform(0.45, 1.15, n)
        self.fc = rng.choice(np.array([ord(c) for c in "++++**..'"]), n)
        # ground pattern
        rr, cc = np.mgrid[0:rows, 0:cols]
        ypx = (rr + 0.5) * ch
        below = ypx > self.horizon + 2
        z = np.where(below, self.focal * self.cam_y / np.maximum(ypx - self.horizon, 1), 1e9)
        fade = np.clip(1.2 - (z - self.cam_d + 2.5) / 16, 0.12, 1.0)
        self.g_char = np.where(below, np.where((cc + rr) % 2 == 0, ord("-"), ord(".")), 0)
        self.g_lum = np.where(below, 0.55 * fade, 0.0)

    def project(self, p, theta):
        c, s = math.cos(theta), math.sin(theta)
        x = p[:, 0] * c + p[:, 2] * s
        z = -p[:, 0] * s + p[:, 2] * c
        depth = z + self.cam_d
        sx = self.W / 2 + self.focal * x / depth
        sy = self.horizon - self.focal * (p[:, 1] - self.cam_y) / depth
        return sx / self.cw, sy / self.ch, depth

    def frame(self, t):
        rows, cols = self.rows, self.cols
        char = np.zeros((rows, cols), np.int32)
        col = np.zeros((rows, cols, 3), np.float32)
        glow = np.zeros((rows, cols, 3), np.float32)
        info = {}

        # ground
        char[:] = self.g_char
        col[:] = np.array([96, 104, 122], np.float32)[None, None] / 255 * self.g_lum[..., None]

        # falling snow (behind the tree)
        fy = (self.fy + self.fv * t) % (rows + 2) - 1
        fx = (self.fx + 0.8 * np.sin(t * 0.9 + self.fs)) % cols
        r, c = fy.astype(int), fx.astype(int)
        ok = (r >= 0) & (r < rows)
        tw = self.fb * (0.6 + 0.4 * np.sin(t * 3 + self.fs * 5))
        char[r[ok], c[ok]] = self.fc[ok]
        col[r[ok], c[ok]] = (np.array([0.85, 0.88, 0.95]) * tw[ok, None])

        # ---- particles
        P = self.P
        age = t - P["t0"]
        vis = age >= 0
        idx = np.nonzero(vis)[0]
        theta = SPIN * t
        if len(idx):
            k = P["k"][idx]
            a = age[idx]
            p = P["p"][idx]
            pj = np.nonzero(P["pop"][idx] & (a < 0.35))[0]       # only particles still popping in
            if len(pj):
                s = a[pj] / 0.35
                back = (1 + 2.70158 * (s - 1) ** 3 + 1.70158 * (s - 1) ** 2)[:, None]
                ctr = P["ctr"][idx[pj]]
                p[pj] = ctr + (p[pj] - ctr) * back
            cx, cy, depth = self.project(p, theta)
            ci, ri = np.floor(cx).astype(int), np.floor(cy).astype(int)
            inside = (ci >= 0) & (ci < cols) & (ri >= 0) & (ri < rows)
            sel = np.nonzero(inside)[0]
            k, a, ci, ri, depth = k[sel], a[sel], ci[sel], ri[sel], depth[sel]
            ii = idx[sel]

            # rotate normals into camera space
            n = P["n"][ii]
            c_, s_ = math.cos(theta), math.sin(theta)
            nx = n[:, 0] * c_ + n[:, 2] * s_
            nz = -n[:, 0] * s_ + n[:, 2] * c_
            ny = n[:, 1]
            diff = np.clip(nx * LIGHT_DIR[0] + ny * LIGHT_DIR[1] + nz * LIGHT_DIR[2], 0, 1)
            facing = np.clip(-nz, 0, 1)
            base = P["base"][ii]
            ph = P["ph"][ii]

            lum = base * (0.38 + 0.62 * diff) * (0.8 + 0.2 * facing)
            # per-kind tweaks
            isT = k == TINSEL
            glint = np.clip(np.sin(t * 6 + ph * TAU * 7), 0, 1) ** 12
            lum = np.where(isT, 0.25 + 0.45 * diff + 0.6 * glint, lum)
            isB = k == BALL
            spec = np.clip(diff, 0, 1) ** 18
            lum = np.where(isB, 0.25 + 0.6 * diff + 0.8 * spec, lum)
            isL = k == LIGHT
            twk = 0.62 + 0.38 * np.sin(t * 4.0 + ph * TAU)
            lum = np.where(isL, twk, lum)
            isG = k == GIFT
            lum = np.where(isG, (0.35 + 0.55 * diff) * P["base"][ii], lum)

            c3 = P["c"][ii].astype(np.float32)
            # white pop when a particle first appears
            fl = np.clip(1 - a / 0.5, 0, 1) ** 1.5
            c3 = c3 * (1 - fl[:, None]) + fl[:, None]
            lum = np.maximum(lum, fl)
            lum = np.clip(lum, 0, 1)

            # z-buffer: draw far -> near, nearest write wins
            order = np.argsort(-(depth - DEPTH_BIAS[k]), kind="stable")
            ri, ci, k, lum, c3 = ri[order], ci[order], k[order], lum[order], c3[order]
            gi = np.zeros(len(k), np.int32)
            for kk in range(6):
                m = k == kk
                if m.any():
                    rmp = RAMP_IDX[kk]
                    gi[m] = rmp[np.clip((lum[m] * (len(rmp) - 1) + 0.5).astype(int), 1, len(rmp) - 1)]
            bright = np.where(isL[order] | isB[order], 0.55 + 0.6 * lum, 0.45 + 0.75 * lum)
            rgb = np.clip(c3 * bright[:, None], 0, 1)
            char[ri, ci] = gi
            col[ri, ci] = rgb
            em = np.where(k == LIGHT, 0.35 * (a[order] > 0.5), np.where(k == TINSEL, 0.12 * glint[order], 0.0))
            gsel = em > 0
            glow[ri[gsel], ci[gsel]] = rgb[gsel] * em[gsel, None]
        info["lights"] = int(((P["k"] == LIGHT) & vis).sum()) // 16

        # ---- star on top
        if t > T_STAR:
            on = float(smooth((t - T_STAR) / 0.3))
            flash = float(np.clip(1 - (t - T_STAR) / 1.0, 0, 1) ** 2)
            tx, ty, _ = self.project(np.array([[0, Y1 + 0.09, 0]]), theta)
            self.star(char, col, glow, float(tx[0]), float(ty[0]),
                      (2.4 + 2.6 * on) * (1 + 0.05 * np.sin(t * 2.0)), t, on, flash)

        # ---- message: big letters appear one by one while the tree is being built
        info["big"] = big = []
        shown_right = -1.0
        j = 0
        for i, chh in enumerate(MESSAGE):
            if chh == " ":
                continue
            tj = T_MSG[0] + (T_MSG[1] - T_MSG[0]) * j / (MSG_N - 1)
            j += 1
            a = t - tj
            if a < 0:
                continue
            s = min(a / 0.35, 1.0) - 1
            scale = 1 + 2.70158 * s ** 3 + 1.70158 * s ** 2          # pop in with a small overshoot
            fl = max(0.0, 1 - a / 0.5) ** 1.5                         # white flash when it appears
            tint = np.array((RED, GOLD, GREEN_BOX)[(j // 2 + int(t * 1.5)) % 3])
            v = 0.85 + 0.25 * np.sin(t * 5 + i)
            rgb = np.clip(tint * v * (1 - fl) + fl, 0, 1)
            x = MSG_X0 + i * MSG_ADV
            big.append((chh, x, scale, rgb, fl))
            shown_right = max(shown_right, x + MSG_ADV / 2)
        if shown_right > 0:                                           # clear a band behind the letters
            c0 = max(int((MSG_X0 - MSG_ADV) // self.cw), 0)
            c1 = min(int(math.ceil((shown_right + MSG_ADV / 2) / self.cw)), cols)
            r0 = max(int((MSG_Y - MSG_PX * 0.8) // self.ch), 0)
            r1 = min(int(math.ceil((MSG_Y + MSG_PX * 0.8) / self.ch)), rows)
            char[r0:r1, c0:c1] = 0

        info["letters"] = int((char > 32).sum())
        return char, col, glow, info

    def star(self, char, col, glow, cx, cy, size, t, on, flash):
        rows, cols = char.shape
        asp = self.cw / self.ch                  # a cell is taller than wide
        tint = np.array(GOLD) + (1 - np.array(GOLD)) * flash
        power = (0.55 + 0.45 * on) * (1 + 1.6 * flash)

        # thin rays first, then a filled five-pointed star on top
        for k in range(8):
            ang = k * TAU / 8 + 0.10 * np.sin(t * 0.7)
            if np.sin(ang) < -0.3:
                continue                         # no rays down into the tree
            vertical = abs(np.cos(ang)) < 0.3
            reach = size * (3.0 + 0.8 * np.sin(t * 3 + k * 1.3)) * (1.0 if k % 2 == 0 else 0.55) * power
            if vertical:
                reach *= 1.0 + 9.0 * flash + 2.0
            chh = ord("-|/\\"[[0, 2, 1, 3][int(round((np.degrees(ang) % 180) / 45)) % 4]])
            for s in np.arange(size * 1.1, reach, 0.5):
                y, x = int(round(cy - np.sin(ang) * s * asp)), int(round(cx + np.cos(ang) * s))
                if 0 <= y < rows and 0 <= x < cols:
                    f = (1 - s / reach) ** 1.3
                    v = f * (0.35 + 0.65 * flash) * (0.5 + 0.5 * on)
                    if v > 0.05 and v > col[y, x].max() * 0.8:
                        char[y, x] = chh
                        col[y, x] = np.clip(tint * (0.25 + 0.9 * v), 0, 1)

        # filled star polygon in cell space
        pts = []
        for i in range(10):
            r = size if i % 2 == 0 else size * 0.45
            a = math.pi / 2 + i * TAU / 10
            pts.append((cx + r * math.cos(a), cy - r * math.sin(a) * asp))
        x0, x1 = int(cx - size - 1), int(cx + size + 2)
        y0, y1 = int(cy - size * asp - 1), int(cy + size * asp + 2)
        for y in range(max(y0, 0), min(y1, rows)):
            for x in range(max(x0, 0), min(x1, cols)):
                if point_in_poly(x + 0.5, y + 0.5, pts):
                    d = math.hypot((x + 0.5 - cx), (y + 0.5 - cy) / asp) / size
                    char[y, x] = ord("@") if d < 0.35 else ord("#")
                    v = 1.0 - 0.25 * d
                    col[y, x] = np.clip(tint * v, 0, 1)
                    glow[y, x] = tint * (0.25 + 0.8 * flash)


def point_in_poly(px, py, poly):
    res = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1 + 1e-12) + x1:
            res = not res
    return res


# ----------------------------------------------------------------------------
# window
# ----------------------------------------------------------------------------

TITLE = "ASCII Christmas Tree"
CW, CH, FONT_PX = 9, 14, 15
COLS, ROWS = 88, 74
W, H = COLS * CW, ROWS * CH
MONO = "consolas,menlo,dejavusansmono,couriernew,monospace"
HINT = "Space pause · R restart · S screenshot · Esc quit"
DIM, ACCENT, SIGN = (96, 104, 122), (255, 196, 90), (176, 168, 196)
BG = (6, 8, 14)


class Renderer:
    def __init__(self, cols=COLS, rows=ROWS, cw=CW, ch=CH, font_px=FONT_PX, hud_px=13):
        self.cols, self.rows, self.cw, self.ch = cols, rows, cw, ch
        self.w, self.h = cols * cw, rows * ch
        font = pygame.font.SysFont(MONO, font_px, bold=True)
        atlas = []
        for code in range(128):
            s = pygame.Surface((cw, ch))
            if code >= 33:
                g = font.render(chr(code), True, (255, 255, 255))
                s.blit(g, ((cw - g.get_width()) // 2, (ch - g.get_height()) // 2))
            atlas.append(pygame.surfarray.array3d(s)[:, :, 0].T)
        self.atlas = np.stack(atlas).astype(np.uint16)       # glyph, CH, CW
        self.hud = pygame.font.SysFont(MONO, hud_px)
        self.big = pygame.font.SysFont(MONO, MSG_PX, bold=True)
        self.bg = np.array(BG, np.uint16)

    def draw(self, surf, char, col, glow, info, t, paused):
        rows, cols, ch, cw = self.rows, self.cols, self.ch, self.cw
        mask = self.atlas[np.clip(char, 0, 127)]                # rows, cols, CH, CW
        c8 = (np.clip(col, 0, 1) * 255).astype(np.uint16)
        img = (mask[..., None] * c8[:, :, None, None, :]) >> 8  # rows, cols, CH, CW, 3
        img = np.maximum(img, self.bg)
        img = img.transpose(0, 2, 1, 3, 4).reshape(rows * ch, cols * cw, 3).astype(np.uint8)
        frame = pygame.image.frombuffer(np.ascontiguousarray(img).tobytes(), (self.w, self.h), "RGB")
        surf.blit(frame, (0, 0))

        # big message letters, each with a soft halo in its own colour
        for chh, x, scale, rgb, fl in info.get("big", []):
            c = tuple(int(v * 255) for v in rgb)
            g = self.big.render(chh, True, c)
            if abs(scale - 1) > 0.01:
                g = pygame.transform.smoothscale(g, (max(1, int(g.get_width() * scale)), max(1, int(g.get_height() * scale))))
            core = self.big.render(chh, True, tuple(int(v * (0.45 + 0.5 * fl)) for v in c))
            hw, hh = core.get_width() * 3, core.get_height() * 2          # black margin so the halo fades out
            pad = pygame.Surface((hw, hh)).convert()
            pad.fill((0, 0, 0))
            pad.blit(core, core.get_rect(center=(hw // 2, hh // 2)))
            halo = pygame.transform.smoothscale(pad, (max(1, hw // 6), max(1, hh // 6)))
            halo = pygame.transform.smoothscale(halo, (int(hw * scale) + 1, int(hh * scale) + 1))
            surf.blit(halo, halo.get_rect(center=(x, MSG_Y)), special_flags=pygame.BLEND_RGB_ADD)
            surf.blit(g, g.get_rect(center=(x, MSG_Y + 1)))

        # soft glow around lights, star and message
        g = glow.copy()
        g = g + 0.6 * (np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 4
        g8 = (np.clip(g * 0.30, 0, 1) * 255).astype(np.uint8)
        small = pygame.image.frombuffer(np.ascontiguousarray(g8).tobytes(), (cols, rows), "RGB")
        big = pygame.transform.smoothscale(small, (self.w, self.h))
        surf.blit(big, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # HUD
        dot = "●" if (int(t * 2) % 2 == 0 or paused) else " "
        s = self.hud.render(f"{dot} t {t:05.2f}s" + ("  paused" if paused else ""), True, ACCENT)
        surf.blit(s, (self.w - s.get_width() - 12, 10))
        y = self.h - 62
        surf.blit(self.hud.render("ascii christmas tree", True, SIGN), (10, y))
        rot = math.degrees(SPIN * t) % 360
        surf.blit(self.hud.render(f"rotation {rot:06.2f}°      lights · {info['lights']}", True, DIM), (10, y + 20))
        surf.blit(self.hud.render(f"letters {info['letters']:,}", True, DIM), (10, y + 40))


def main():
    pygame.init()
    shots = None
    if "--shots" in sys.argv:
        shots = [float(v) for v in sys.argv[sys.argv.index("--shots") + 1].split(",")]
        screen = pygame.display.set_mode((W, H))
    else:
        screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption(f"{TITLE}  ·  {HINT}")
    scene = Scene(COLS, ROWS, CW, CH)
    rend = Renderer()

    if shots:
        for ts in shots:
            screen.fill(BG)
            rend.draw(screen, *scene.frame(ts), ts, False)
            pygame.image.save(screen, f"shot_{ts:05.2f}.png")
        return

    clock = pygame.time.Clock()
    t, paused, running = 0.0, False, True
    while running:
        dt = clock.tick(30) / 1000.0
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    running = False
                elif e.key == pygame.K_SPACE:
                    paused = not paused
                elif e.key == pygame.K_r:
                    t = 0.0
                elif e.key == pygame.K_s:
                    name = datetime.datetime.now().strftime("tree_%Y%m%d_%H%M%S.png")
                    pygame.image.save(screen, name)
                    print("saved", name)
        if not paused:
            t += min(dt, 0.1)
            if t >= LOOP:
                t = 0.0
        screen.fill(BG)
        rend.draw(screen, *scene.frame(t), t, paused)
        pygame.display.flip()
    pygame.quit()


if __name__ == "__main__":
    main()
