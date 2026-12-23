"""Innocent cat beside a knocked-over coffee mug: pure-stdlib 1024x1024 PNG renderer."""
import math
import struct
import zlib
from pathlib import Path

W = H = 1024
MAX_BYTES = 1024 * 1024


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color, alpha=1.0):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            if alpha >= 1.0:
                self.px[i:i + 3] = bytes(color)
            else:
                for k in range(3):
                    self.px[i + k] = int(self.px[i + k] * (1 - alpha) + color[k] * alpha)

    def gradient(self, top, bottom):
        for y in range(H):
            t = y / (H - 1)
            c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
            self.px[y * W * 3:(y + 1) * W * 3] = bytes(c) * W

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0, ring=0, a0=None, a1=None):
        for y in range(int(cy - ry - 2), int(cy + ry + 3)):
            for x in range(int(cx - rx - 2), int(cx + rx + 3)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 > 1.0:
                    continue
                if ring:
                    ix, iy = max(rx - ring, 1), max(ry - ring, 1)
                    if ((x - cx) / ix) ** 2 + ((y - cy) / iy) ** 2 <= 1.0:
                        continue
                if a0 is not None:
                    ang = math.degrees(math.atan2(y - cy, x - cx)) % 360
                    lo, hi = a0 % 360, a1 % 360
                    if not (lo <= ang <= hi if lo <= hi else (ang >= lo or ang <= hi)):
                        continue
                self.set(x, y, color, alpha)

    def circle(self, cx, cy, r, color, **kw):
        self.ellipse(cx, cy, r, r, color, **kw)

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)):
                self.set(x, y, color, alpha)

    def rounded_rect(self, x0, y0, x1, y1, r, color, alpha=1.0):
        self.rect(x0 + r, y0, x1 - r, y1, color, alpha)
        self.rect(x0, y0 + r, x1, y1 - r, color, alpha)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color, alpha=alpha)

    def polygon(self, pts, color, alpha=1.0):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            for x in range(int(min(xs)), int(max(xs)) + 1):
                inside = False
                j = len(pts) - 1
                for i in range(len(pts)):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                if inside:
                    self.set(x, y, color, alpha)

    def line(self, x0, y0, x1, y1, width, color, alpha=1.0):
        r = width / 2
        length2 = max((x1 - x0) ** 2 + (y1 - y0) ** 2, 1)
        for y in range(int(min(y0, y1) - r - 2), int(max(y0, y1) + r + 3)):
            for x in range(int(min(x0, x1) - r - 2), int(max(x0, x1) + r + 3)):
                t = max(0.0, min(1.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / length2))
                if (x - (x0 + t * (x1 - x0))) ** 2 + (y - (y0 + t * (y1 - y0))) ** 2 <= r * r:
                    self.set(x, y, color, alpha)

    def curve(self, p0, p1, p2, width, color, alpha=1.0):
        for i in range(81):
            t = i / 80
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            self.circle(x, y, width / 2, color, alpha=alpha)

    def save_png(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

        def chunk(kind, data):
            return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        assert len(png) <= MAX_BYTES, f"PNG is {len(png)} bytes, cap is {MAX_BYTES}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(png)
        return len(png)


INK = (66, 48, 42)
FUR = (240, 166, 86)
FUR_D = (205, 122, 52)
CREAM = (255, 243, 222)
PINK = (244, 150, 150)
TEAL = (52, 158, 168)
COFFEE = (96, 58, 34)
COFFEE_L = (140, 92, 54)
WHITE = (255, 255, 252)
GOLD = (250, 205, 84)


def paw_print(c, x, y, s, alpha=0.85):
    c.ellipse(x, y, int(20 * s), int(16 * s), COFFEE, alpha=alpha)
    for dx, dy in ((-22, -18), (0, -26), (22, -18)):
        c.circle(x + int(dx * s), y + int(dy * s), max(int(8 * s), 2), COFFEE, alpha=alpha)


def draw(c):
    c.gradient((252, 236, 210), (240, 206, 168))
    # wall dots / wallpaper
    for gy in range(70, 760, 110):
        for gx in range(60 + (gy // 110 % 2) * 55, 1024, 110):
            c.circle(gx, gy, 7, (232, 196, 152), alpha=0.7)

    # window, upper left
    c.rounded_rect(64, 64, 330, 380, 24, (150, 104, 72))
    c.rounded_rect(84, 84, 310, 360, 16, (174, 222, 242))
    c.circle(156, 142, 30, GOLD)
    c.ellipse(162, 300, 62, 30, WHITE, alpha=0.9)
    c.ellipse(258, 330, 48, 22, WHITE, alpha=0.85)
    c.rect(188, 84, 206, 360, (150, 104, 72))
    c.rect(84, 212, 310, 230, (150, 104, 72))
    c.polygon([(64, 64), (132, 64), (112, 380), (64, 380)], (205, 92, 88))   # curtains
    c.polygon([(330, 64), (262, 64), (282, 380), (330, 380)], (205, 92, 88))
    for x in (88, 306):
        c.line(x, 90, x - 6, 360, 8, (176, 70, 68))

    # crooked picture frame, upper right (the chaos evidence)
    c.polygon([(700, 96), (950, 150), (916, 368), (666, 314)], (150, 104, 72))
    c.polygon([(722, 122), (922, 166), (896, 340), (696, 296)], (214, 236, 230))
    # little fish in the picture
    c.ellipse(808, 238, 66, 34, TEAL)
    c.polygon([(866, 238), (910, 208), (910, 268)], TEAL)
    c.circle(772, 230, 8, INK)
    c.circle(742, 196, 10, (150, 205, 225))
    c.circle(724, 172, 7, (150, 205, 225))

    # floor / tabletop
    c.rect(0, 782, W, H, (186, 132, 88))
    c.rect(0, 782, W, 800, (160, 108, 68))
    for y in (852, 922, 986):
        c.line(0, y, W, y, 6, (160, 108, 68), alpha=0.8)
    for x, y in ((140, 820), (520, 888), (900, 820), (300, 956), (720, 956)):
        c.ellipse(x, y, 46, 8, (160, 108, 68), alpha=0.55)
    # rug under the cat
    c.ellipse(392, 926, 330, 82, (205, 92, 88))
    c.ellipse(392, 926, 330, 82, (176, 70, 68), ring=10)
    c.ellipse(392, 926, 252, 56, (232, 140, 128), ring=8)

    # scattered papers, left
    c.polygon([(52, 884), (238, 852), (268, 950), (82, 982)], WHITE)
    c.polygon([(92, 838), (252, 856), (238, 946), (78, 928)], (246, 240, 228))
    for i in range(4):
        c.line(112, 874 + i * 18, 218, 884 + i * 18, 6, (180, 190, 205))
    c.line(70, 970, 220, 916, 13, GOLD)      # pencil
    c.polygon([(220, 916), (248, 906), (232, 930)], CREAM)
    c.circle(66, 972, 10, PINK)

    # --- cat: sitting very calmly, very innocently ---
    c.ellipse(402, 946, 252, 46, (120, 78, 52), alpha=0.35)     # shadow
    # tail curled around the front, tip resting by the paws
    c.curve((214, 812), (168, 946), (392, 966), 72, INK)
    c.curve((214, 812), (168, 946), (392, 966), 60, FUR)
    for tx, ty in ((196, 896), (238, 940), (308, 958)):
        c.line(tx, ty - 24, tx + 12, ty + 24, 14, FUR_D)
    c.ellipse(398, 962, 38, 27, CREAM)
    # haunches + body
    c.ellipse(228, 806, 108, 138, INK)
    c.ellipse(228, 802, 100, 130, FUR)
    c.ellipse(576, 806, 108, 138, INK)
    c.ellipse(576, 802, 100, 130, FUR)
    c.ellipse(402, 664, 236, 248, INK)
    c.ellipse(402, 660, 228, 240, FUR)
    c.ellipse(402, 716, 142, 168, CREAM)                          # belly
    for sx, sy in ((238, 620), (228, 700), (566, 620), (576, 700)):
        c.curve((sx - 34, sy), (sx, sy + 16), (sx + 34, sy), 14, FUR_D)
    # front legs, paws placed neatly together
    for lx in (330, 474):
        c.rounded_rect(lx - 46, 724, lx + 46, 924, 42, INK)
        c.rounded_rect(lx - 39, 724, lx + 39, 917, 36, FUR)
        c.ellipse(lx, 902, 52, 34, INK)
        c.ellipse(lx, 900, 46, 29, CREAM)
        c.line(lx - 16, 884, lx - 16, 906, 6, (214, 190, 168))
        c.line(lx + 16, 884, lx + 16, 906, 6, (214, 190, 168))
    # coffee stain on the right paw — the tell
    c.ellipse(474, 912, 34, 17, COFFEE, alpha=0.75)
    c.circle(446, 896, 10, COFFEE, alpha=0.75)
    c.circle(502, 894, 9, COFFEE, alpha=0.75)

    # head
    c.polygon([(238, 330), (224, 118), (392, 218)], INK)
    c.polygon([(566, 330), (580, 118), (412, 218)], INK)
    c.polygon([(252, 314), (242, 146), (378, 226)], FUR)
    c.polygon([(552, 314), (562, 146), (426, 226)], FUR)
    c.polygon([(272, 288), (266, 182), (350, 234)], PINK)
    c.polygon([(532, 288), (538, 182), (454, 234)], PINK)
    c.ellipse(402, 394, 222, 198, INK)
    c.ellipse(402, 390, 214, 190, FUR)
    c.ellipse(402, 478, 128, 86, CREAM)                           # muzzle
    for sx in (340, 402, 464):                                    # forehead stripes
        c.curve((sx, 212), (sx + 6, 252), (sx, 288), 15, FUR_D)
    for sx, sy, ex in ((214, 420, 268), (222, 472, 274), (590, 420, 536), (582, 472, 530)):
        c.line(sx, sy, ex, sy + 10, 13, FUR_D)
    c.ellipse(268, 484, 42, 27, PINK, alpha=0.6)
    c.ellipse(536, 484, 42, 27, PINK, alpha=0.6)
    # wide innocent eyes, looking up and away from the mug
    for ex in (322, 482):
        c.ellipse(ex, 398, 44, 52, WHITE)
        c.ellipse(ex, 398, 44, 52, INK, ring=6)
        c.ellipse(ex - 12, 384, 27, 34, (88, 160, 104))
        c.ellipse(ex - 12, 384, 14, 23, INK)
        c.circle(ex - 21, 370, 9, WHITE)
        c.circle(ex - 2, 400, 5, WHITE)
    c.curve((282, 330), (322, 312), (364, 330), 12, FUR_D)        # raised brows
    c.curve((440, 330), (482, 312), (522, 330), 12, FUR_D)
    c.polygon([(382, 462), (422, 462), (402, 486)], (226, 110, 124))  # nose
    c.ellipse(402, 512, 17, 13, (150, 84, 84))                    # tiny 'o' mouth
    c.ellipse(402, 512, 17, 13, INK, ring=5)
    for wy, tilt in ((452, -16), (478, 0), (504, 16)):            # whiskers
        c.line(292, wy, 176, wy + tilt, 6, (190, 168, 150))
        c.line(512, wy, 628, wy + tilt, 6, (190, 168, 150))
    # halo, slightly askew
    c.ellipse(402, 138, 118, 30, GOLD, ring=15)
    c.ellipse(402, 138, 118, 30, (255, 236, 170), ring=6)
    for sx, sy, s in ((238, 128, 20), (572, 104, 16)):
        c.polygon([(sx, sy - s), (sx + s // 4, sy - s // 4), (sx + s, sy), (sx + s // 4, sy + s // 4),
                   (sx, sy + s), (sx - s // 4, sy + s // 4), (sx - s, sy), (sx - s // 4, sy - s // 4)], GOLD)

    # --- knocked-over mug + spill ---
    c.ellipse(772, 942, 238, 52, (120, 78, 52), alpha=0.35)
    # spill puddle spreading toward the cat and the edge
    for cx, cy, rx, ry in ((822, 946, 198, 50), (694, 922, 88, 32), (930, 916, 84, 30), (776, 982, 140, 34)):
        c.ellipse(cx, cy, rx, ry, COFFEE)
    for cx, cy, rx, ry in ((800, 938, 150, 30), (700, 916, 70, 18)):
        c.ellipse(cx, cy, rx, ry, COFFEE_L, alpha=0.8)
    c.ellipse(856, 930, 74, 13, (196, 146, 96), alpha=0.75)       # glossy streaks
    c.ellipse(742, 962, 96, 12, (196, 146, 96), alpha=0.55)
    c.ellipse(946, 992, 26, 34, COFFEE)                           # drip over the edge
    c.circle(946, 1018, 12, COFFEE)
    # mug lying on its side, mouth facing right, handle arcing up
    c.ellipse(706, 758, 62, 52, INK, ring=21, a0=180, a1=360)
    c.ellipse(706, 758, 62, 52, TEAL, ring=13, a0=180, a1=360)
    c.polygon([(652, 742), (852, 782), (838, 916), (640, 884)], INK)
    c.polygon([(660, 752), (844, 790), (831, 906), (649, 876)], TEAL)
    c.polygon([(664, 796), (840, 830), (836, 866), (660, 838)], (255, 243, 222))  # stripe
    c.ellipse(748, 800, 19, 15, CREAM)                            # paw badge on the mug
    for dx, dy in ((-20, -16), (0, -22), (20, -16)):
        c.circle(748 + dx, 800 + dy, 8, CREAM)
    c.ellipse(848, 850, 40, 66, INK)
    c.ellipse(848, 850, 34, 60, CREAM)
    c.ellipse(850, 850, 24, 48, COFFEE)                           # coffee still inside
    c.ellipse(856, 824, 10, 20, COFFEE_L, alpha=0.9)
    # splash droplets
    for dx, dy, r in ((902, 764, 11), (942, 812, 9), (884, 714, 8), (640, 700, 8), (966, 880, 10), (612, 852, 9)):
        c.circle(dx, dy, r, COFFEE)
        c.circle(dx - r // 3, dy - r // 3, max(r // 3, 2), COFFEE_L)
    # paw-print trail from the spill back to the cat
    paw_print(c, 612, 982, 1.0)
    paw_print(c, 548, 950, 0.9)
    paw_print(c, 496, 982, 0.8, alpha=0.75)


def main() -> None:
    canvas = Canvas()
    draw(canvas)
    try:
        out = Path("/output/entry.png")
        size = canvas.save_png(out)
    except OSError:
        out = Path("output/entry.png")
        size = canvas.save_png(out)
    print(f"innocent cat, spilled coffee: {W}x{H} PNG, {size} bytes (cap {MAX_BYTES}) -> {out}")


if __name__ == "__main__":
    main()
