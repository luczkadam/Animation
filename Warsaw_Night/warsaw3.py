import math
import os
import random
import struct
import sys
import tempfile
import time
import tkinter
import turtle
import wave

# Zabezpieczenie przed otwarciem dwóch okien animacji jednocześnie
if os.name == "nt":
    import msvcrt

    _lock_path = os.path.join(tempfile.gettempdir(), "warsaw3_single_instance.lock")
    _lock_file = open(_lock_path, "w")
    try:
        msvcrt.locking(_lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        sys.exit(0)

try:
    import winsound
except ImportError:
    winsound = None

random.seed(42)
st = turtle.Screen()
# startx=68 ustawia okno na równi z numerami wierszy w VS Code
st.setup(900, 620, startx=68, starty=125)
st.colormode(255)
st.bgcolor((10, 14, 34))
st.title("Warsaw at Night - Pure Python")
st.tracer(0)

# Okno animacji otwiera się na pierwszym planie i ukrywa kursor myszy nad oknem
root = st.getcanvas().winfo_toplevel()
root.config(cursor="none")
st.getcanvas().config(cursor="none")
root.lift()
root.focus_force()
root.attributes("-topmost", True)
root.after(500, lambda: root.attributes("-topmost", False))

HORIZON = -115
GOLD = (255, 215, 110)
WARM = (255, 232, 165)
CREAM = (242, 226, 195)
SANDSTONE = (212, 176, 128)
SAND_DARK = (168, 132, 92)
RED = (218, 44, 54)
WHITE = (245, 247, 252)
YELLOW = (245, 200, 45)
STEEL = (185, 202, 224)
COPPER_GREEN = (48, 122, 96)


def create_bus_chime_file():
    """Generuje dwutonowy gong autobusowy (E5 -> C5) i zapisuje jako plik WAV."""
    sample_rate = 22050
    notes = [
        (659.25, 0.23),  # Ton 1: E5 ("ding")
        (523.25, 0.42),  # Ton 2: C5 ("dong")
    ]
    frames = bytearray()

    for freq, duration in notes:
        total_samples = int(sample_rate * duration)
        for i in range(total_samples):
            t = i / sample_rate
            attack = min(1.0, t / 0.015)
            decay = math.exp(-5.5 * t)
            envelope = attack * decay * 0.35

            signal = (
                math.sin(2 * math.pi * freq * t)
                + 0.25 * math.sin(2 * math.pi * (freq * 2) * t)
            )
            sample = int(max(-32767, min(32767, signal * envelope * 32767)))
            frames.extend(struct.pack("<h", sample))

    chime_path = os.path.join(tempfile.gettempdir(), "warsaw_bus_chime.wav")
    with wave.open(chime_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)
    return chime_path


CHIME_PATH = create_bus_chime_file()


def play_bus_chime():
    """Odtwarza gong informujący o nowym obiekcie bez zatrzymywania animacji."""
    if winsound is not None:
        try:
            winsound.PlaySound(CHIME_PATH, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception:
            pass


def pen():
    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)
    t.penup()
    return t


def box(t, x, y, w, h, col):
    t.fillcolor(col)
    t.goto(x, y)
    t.begin_fill()
    for dx, dy in [(w, 0), (0, h), (-w, 0), (0, -h)]:
        t.goto(t.xcor() + dx, t.ycor() + dy)
    t.end_fill()


def poly(t, pts, col):
    t.fillcolor(col)
    t.goto(pts[0])
    t.begin_fill()
    for p in pts[1:]:
        t.goto(p)
    t.goto(pts[0])
    t.end_fill()


def disc(t, x, y, r, col):
    t.goto(x, y - r)
    t.fillcolor(col)
    t.begin_fill()
    t.circle(r)
    t.end_fill()


def line(t, pts, col, w=2):
    t.pencolor(col)
    t.pensize(w)
    t.goto(pts[0])
    t.pendown()
    for p in pts[1:]:
        t.goto(p)
    t.penup()


bg = pen()
city = pen()
pkin_pen = pen()
bridge_pen = pen()
twinkle_pen = pen()
anim_pen = pen()
fw_pen = pen()
label_pen = pen()

STARS = []
LIGHTS = []
BEACONS = []


def draw_sky_and_wisla():
    for i in range(44):
        k = i / 43
        col = (int(12 + 28 * (1 - k)), int(16 + 24 * (1 - k)), int(40 + 42 * (1 - k)))
        box(bg, -450, HORIZON + i * 10, 900, 11, col)

    disc(bg, 115, 225, 20, CREAM)
    disc(bg, 106, 231, 18, (15, 20, 46))

    while len(STARS) < 70:
        sx = random.randint(-435, 435)
        sy = random.randint(-30, 295)
        if math.hypot(sx - 115, sy - 225) > 35:
            STARS.append((sx, sy, random.choice([1.4, 1.8, 2.2])))

    for i in range(20):
        k = i / 19
        col = (int(20 - 10 * k), int(34 - 16 * k), int(72 - 30 * k))
        box(bg, -450, HORIZON - (i + 1) * 10, 900, 11, col)


def draw_varso():
    x0 = -405
    box(city, x0, HORIZON, 56, 225, (32, 54, 84))
    box(city, x0 + 34, HORIZON, 22, 225, (22, 38, 62))
    box(city, x0 + 6, HORIZON + 225, 44, 42, (38, 64, 98))
    box(city, x0 + 32, HORIZON + 225, 18, 42, (25, 44, 70))
    box(city, x0 + 13, HORIZON + 267, 30, 28, (46, 76, 114))

    for rx in [x0 + 11, x0 + 22, x0 + 34, x0 + 45]:
        line(city, [(rx, HORIZON), (rx, HORIZON + 225)], (78, 122, 168), 1)
    for rx in [x0 + 16, x0 + 28, x0 + 39]:
        line(city, [(rx, HORIZON + 225), (rx, HORIZON + 267)], (86, 132, 178), 1)

    for wy in range(HORIZON + 12, HORIZON + 220, 11):
        for wx in [x0 + 4, x0 + 15, x0 + 26, x0 + 38]:
            if random.random() > 0.35:
                LIGHTS.append((wx, wy, 5, 3))

    spire_x = x0 + 28
    line(city, [(spire_x, HORIZON + 295), (spire_x, HORIZON + 385)], STEEL, 2)
    for bar_y in [HORIZON + 320, HORIZON + 345, HORIZON + 368]:
        line(city, [(spire_x - 5, bar_y), (spire_x + 5, bar_y)], STEEL, 1)
    BEACONS.append((spire_x, HORIZON + 387))


def draw_pkin():
    cx = -235
    box(pkin_pen, cx - 96, HORIZON, 192, 34, SAND_DARK)
    box(pkin_pen, cx - 92, HORIZON + 34, 184, 5, CREAM)
    for px in range(cx - 86, cx + 88, 12):
        box(pkin_pen, px, HORIZON + 4, 5, 26, SANDSTONE)

    box(pkin_pen, cx - 76, HORIZON + 39, 152, 36, SANDSTONE)
    box(pkin_pen, cx - 78, HORIZON + 75, 156, 4, CREAM)
    for tx in [cx - 74, cx - 56, cx + 56, cx + 74]:
        poly(pkin_pen, [(tx - 3, HORIZON + 79), (tx + 3, HORIZON + 79), (tx, HORIZON + 92)], CREAM)

    box(pkin_pen, cx - 42, HORIZON + 79, 84, 108, SANDSTONE)
    for rx in range(cx - 34, cx + 36, 11):
        line(pkin_pen, [(rx, HORIZON + 79), (rx, HORIZON + 187)], SAND_DARK, 2)
    for wy in range(HORIZON + 88, HORIZON + 182, 12):
        for wx in range(cx - 31, cx + 28, 11):
            LIGHTS.append((wx, wy, 5, 6))

    box(pkin_pen, cx - 47, HORIZON + 187, 94, 8, CREAM)
    for tx in [cx - 43, cx - 29, cx + 29, cx + 43]:
        box(pkin_pen, tx - 3, HORIZON + 195, 6, 12, SANDSTONE)
        poly(pkin_pen, [(tx - 4, HORIZON + 207), (tx + 4, HORIZON + 207), (tx, HORIZON + 219)], CREAM)

    box(pkin_pen, cx - 25, HORIZON + 195, 50, 44, SANDSTONE)
    box(pkin_pen, cx - 27, HORIZON + 239, 54, 4, CREAM)
    disc(pkin_pen, cx, HORIZON + 218, 12, GOLD)
    disc(pkin_pen, cx, HORIZON + 218, 9, (34, 34, 52))
    line(pkin_pen, [(cx, HORIZON + 218), (cx, HORIZON + 225)], CREAM, 2)
    line(pkin_pen, [(cx, HORIZON + 218), (cx + 6, HORIZON + 218)], CREAM, 2)

    box(pkin_pen, cx - 17, HORIZON + 243, 34, 24, SANDSTONE)
    poly(pkin_pen, [(cx - 14, HORIZON + 267), (cx + 14, HORIZON + 267), (cx + 7, HORIZON + 292), (cx - 7, HORIZON + 292)], CREAM)
    line(pkin_pen, [(cx, HORIZON + 292), (cx, HORIZON + 345)], CREAM, 3)
    BEACONS.append((cx, HORIZON + 347))


def draw_zlota44():
    sail_pts = [
        (-112, HORIZON),
        (-48, HORIZON),
        (-50, HORIZON + 135),
        (-55, HORIZON + 198),
        (-104, HORIZON + 246),
        (-115, HORIZON + 145),
    ]
    poly(city, sail_pts, (42, 86, 134))

    left_edge = [
        (-112, HORIZON),
        (-96, HORIZON),
        (-99, HORIZON + 145),
        (-92, HORIZON + 236),
        (-104, HORIZON + 246),
        (-115, HORIZON + 145),
    ]
    poly(city, left_edge, (86, 152, 206))

    for i in range(14):
        y_l = HORIZON + 14 + i * 15
        y_r = y_l - 8
        if y_r > HORIZON + 6:
            line(city, [(-110 + i * 0.5, y_l), (-53 - i * 0.3, y_r)], (135, 202, 242), 2)
            LIGHTS.append((-92 + (i % 3) * 10, y_l - 6, 12, 3))


def draw_warsaw_spire():
    cx = 12
    steps = 20
    h_total = 218
    left_pts = []
    right_pts = []

    for i in range(steps + 1):
        t = i / steps
        y = HORIZON + t * h_total
        half_w = 20 + 40 * ((t - 0.55) ** 2)
        left_pts.append((cx - half_w, y))
        right_pts.append((cx + half_w, y))

    body_pts = left_pts + list(reversed(right_pts))
    poly(city, body_pts, (48, 72, 108))
    poly(city, [left_pts[-3], left_pts[-1], right_pts[-1], right_pts[-3]], (165, 198, 232))
    line(city, [(cx, HORIZON), (cx, HORIZON + h_total)], (95, 135, 178), 1)

    for wy in range(HORIZON + 14, HORIZON + 195, 14):
        for dx in [-14, -4, 6]:
            LIGHTS.append((cx + dx, wy, 6, 4))

    line(city, [(cx - 7, HORIZON + h_total), (cx - 7, HORIZON + h_total + 46)], STEEL, 2)
    line(city, [(cx + 7, HORIZON + h_total), (cx + 7, HORIZON + h_total + 46)], STEEL, 2)
    BEACONS.append((cx - 7, HORIZON + h_total + 48))
    BEACONS.append((cx + 7, HORIZON + h_total + 48))


def draw_pge_narodowy():
    nx = 185
    ny = HORIZON + 24
    cols = 14

    for row in range(2):
        y0 = ny + row * 22
        y1 = y0 + 22
        w_bot = 82 + row * 10
        w_top = w_bot + 10
        for c in range(cols):
            t0 = c / cols
            t1 = (c + 1) / cols
            x0_b = nx - w_bot + t0 * 2 * w_bot
            x1_b = nx - w_bot + t1 * 2 * w_bot
            x0_t = nx - w_top + t0 * 2 * w_top
            x1_t = nx - w_top + t1 * 2 * w_top
            panel_col = RED if (c + row) % 2 == 0 else WHITE
            poly(city, [(x0_b, y0), (x1_b, y0), (x1_t, y1), (x0_t, y1)], panel_col)

    box(city, nx - 104, ny + 44, 208, 6, WHITE)
    for m in range(-5, 6):
        mx_base = nx + m * 17
        mx_top = nx + m * 20
        line(city, [(mx_base, ny + 50), (mx_top, ny + 76)], (215, 224, 238), 1)

    line(city, [(nx, ny + 50), (nx, ny + 96)], WHITE, 2)
    box(city, nx, ny + 88, 16, 5, WHITE)
    box(city, nx, ny + 83, 16, 5, RED)


def draw_royal_castle_and_old_town():
    townhouses = [
        (236, 26, 48, (148, 86, 68)),
        (263, 24, 54, (176, 124, 76)),
        (288, 26, 46, (132, 74, 66)),
    ]
    for bx, bw, bh, bcol in townhouses:
        box(city, bx, HORIZON, bw, bh, bcol)
        poly(city, [(bx - 1, HORIZON + bh), (bx + bw + 1, HORIZON + bh), (bx + bw / 2, HORIZON + bh + 16)], (156, 52, 46))
        for wy in range(HORIZON + 10, HORIZON + bh - 8, 12):
            LIGHTS.append((bx + 6, wy, 4, 5))
            LIGHTS.append((bx + bw - 10, wy, 4, 5))

    zx0 = 316
    zw = 114
    zh = 58
    box(city, zx0, HORIZON, zw, zh, (152, 58, 52))
    poly(city, [(zx0 - 3, HORIZON + zh), (zx0 + zw + 3, HORIZON + zh), (zx0 + zw - 8, HORIZON + zh + 16), (zx0 + 8, HORIZON + zh + 16)], (118, 42, 38))

    for wy in range(HORIZON + 10, HORIZON + zh - 8, 14):
        for wx in range(zx0 + 8, zx0 + zw - 10, 13):
            LIGHTS.append((wx, wy, 5, 6))

    tx = zx0 + zw // 2
    box(city, tx - 11, HORIZON + zh, 22, 34, (168, 66, 58))
    disc(city, tx, HORIZON + zh + 18, 6, GOLD)
    poly(city, [(tx - 14, HORIZON + zh + 34), (tx + 14, HORIZON + zh + 34), (tx + 9, HORIZON + zh + 50), (tx - 9, HORIZON + zh + 50)], COPPER_GREEN)
    box(city, tx - 5, HORIZON + zh + 50, 10, 8, CREAM)
    poly(city, [(tx - 8, HORIZON + zh + 58), (tx + 8, HORIZON + zh + 58), (tx, HORIZON + zh + 82)], COPPER_GREEN)
    line(city, [(tx, HORIZON + zh + 82), (tx, HORIZON + zh + 94)], GOLD, 2)


def draw_swietokrzyski_bridge():
    by = HORIZON - 16
    px = 135
    pylon_top_y = by + 132

    cable_targets = [-115, -92, -70, -48, -26, 26, 48, 70, 92, 115, 138]
    for dx in cable_targets:
        line(bridge_pen, [(px, pylon_top_y - 8), (px + dx, by + 6)], (205, 218, 236), 1)

    box(bridge_pen, -450, by, 900, 7, (54, 64, 88))
    box(bridge_pen, -450, by + 7, 900, 2, STEEL)

    line(bridge_pen, [(px - 22, by - 22), (px, pylon_top_y)], (226, 234, 245), 5)
    line(bridge_pen, [(px + 22, by - 22), (px, pylon_top_y)], (226, 234, 245), 5)
    line(bridge_pen, [(px - 11, by + 56), (px + 11, by + 56)], (226, 234, 245), 4)


def get_active_landmark(bus_center):
    landmarks = [
        (-445, -340, "VARSO TOWER", -375, 278),
        (-340, -130, "PAŁAC KULTURY I NAUKI", -235, 242),
        (-130, -35, "ZŁOTA 44", -82, 145),
        (-35, 65, "WARSAW SPIRE", 12, 162),
        (65, 155, "MOST ŚWIĘTOKRZYSKI", 118, 16),
        (155, 245, "PGE NARODOWY", 195, 20),
        (245, 315, "STARE MIASTO", 275, -28),
        (315, 445, "ZAMEK KRÓLEWSKI", 373, 50),
    ]
    for x_min, x_max, name, lx, ly in landmarks:
        if x_min <= bus_center < x_max:
            return name, lx, ly
    return None


last_landmark_name = None


def draw_subtle_building_label(bus_center):
    global last_landmark_name
    label_pen.clear()
    landmark = get_active_landmark(bus_center)

    if not landmark:
        last_landmark_name = None
        return

    name, lx, ly = landmark

    if name != last_landmark_name:
        play_bus_chime()
        last_landmark_name = name

    label_pen.goto(lx, ly)
    label_pen.pencolor((220, 230, 248))
    label_pen.write(name, align="center", font=("Arial", 10, "bold"))
    line(label_pen, [(lx - 16, ly - 4), (lx + 16, ly - 4)], GOLD, 1)


# Rysowanie panoramy krok po kroku
for step_fn, pause in [
    (draw_sky_and_wisla, 0.25),
    (draw_varso, 0.25),
    (draw_pkin, 0.30),
    (draw_zlota44, 0.25),
    (draw_warsaw_spire, 0.25),
    (draw_pge_narodowy, 0.25),
    (draw_royal_castle_and_old_town, 0.25),
    (draw_swietokrzyski_bridge, 0.30),
]:
    step_fn()
    st.update()
    time.sleep(pause)

FW_COLS = [(255, 85, 95), (255, 215, 75), (95, 215, 255), (255, 255, 255), (205, 130, 255)]
SHOWS = [
    (15, 210, 175, FW_COLS[0]),
    (75, 285, 200, FW_COLS[1]),
    (140, 155, 190, FW_COLS[2]),
    (205, 265, 170, FW_COLS[3]),
    (270, 220, 205, FW_COLS[4]),
]
by = HORIZON - 16
n = 0


def animate():
    global n
    try:
        twinkle_pen.clear()
        anim_pen.clear()
        fw_pen.clear()

        for i, (sx, sy, sr) in enumerate(STARS):
            if (n + i) % 14 < 10:
                disc(twinkle_pen, sx, sy, sr, CREAM)

        for i, (lx, ly, lw, lh) in enumerate(LIGHTS):
            if (n // 9 + i) % 6 != 0:
                box(twinkle_pen, lx, ly, lw, lh, WARM)

        if (n // 12) % 2 == 0:
            for bx, by_pos in BEACONS:
                disc(twinkle_pen, bx, by_pos, 3, RED)

        # Autobus ZTM jeżdżący w nieskończoność
        bus_x = -480 + (n * 3) % 960
        box(anim_pen, bus_x, by + 9, 36, 6, YELLOW)
        box(anim_pen, bus_x, by + 15, 36, 5, RED)
        disc(anim_pen, bus_x + 7, by + 9, 2.5, (20, 20, 25))
        disc(anim_pen, bus_x + 29, by + 9, 2.5, (20, 20, 25))

        # Subtelny napis nad budynkiem + gong przy zmianie obiektu
        draw_subtle_building_label(bus_x + 18)

        # Odbicia w Wiśle
        for r in range(15):
            ry = HORIZON - 26 - r * 12
            rx = math.sin(n * 0.14 + r) * 14 + ((r * 53) % 720 - 360)
            box(anim_pen, rx, ry, 32 - r, 2, (110, 135, 175))

        # Zapętlone fajerwerki
        cycle = n % 340
        for start, fx, fy, fcol in SHOWS:
            dt = cycle - start
            if 0 <= dt < 45:
                for k in range(18):
                    ang = k * (2 * math.pi / 18)
                    dist = dt * 1.9
                    px_fw = fx + math.cos(ang) * dist
                    py_fw = fy + math.sin(ang) * dist - 0.04 * (dt ** 2)
                    disc(fw_pen, px_fw, py_fw, max(1, 3 - dt * 0.05), fcol)

        st.update()
        n += 1
        st.ontimer(animate, 25)
    except (turtle.Terminator, tkinter.TclError):
        pass


animate()
st.mainloop()