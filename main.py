"""Deterministic, standard-library-only editorial cartoon renderer."""
import math
import os
import struct
import zlib

WIDTH = HEIGHT = 1024
SCALE = 2
INK = '#382e30'
WALL = '#f2dfbd'
FLOOR = '#cf9c73'
TEAL = '#24676a'
TEAL_LIGHT = '#3b8583'
TEAL_DARK = '#174b52'
GOLD = '#dea044'
HONEY = '#f3bf60'
AMBER = '#b97831'
CREAM = '#ffe2a0'
WHITE = '#fffdf4'
FLUFF_SHADE = '#cbd8d6'
PIXELS = bytearray(WIDTH * HEIGHT * SCALE * SCALE * 3)


def rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def polygon(points, color):
    pts = [(x * SCALE, y * SCALE) for x, y in points]
    fill = bytes(rgb(color))
    for y in range(max(0, int(min(p[1] for p in pts))), min(HEIGHT * SCALE, math.ceil(max(p[1] for p in pts)))):
        sy = y + 0.5
        hits = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            if (a[1] <= sy < b[1]) or (b[1] <= sy < a[1]):
                hits.append(a[0] + (sy - a[1]) * (b[0] - a[0]) / (b[1] - a[1]))
        hits.sort()
        for left, right in zip(hits[::2], hits[1::2]):
            lo = max(0, math.ceil(left - 0.5))
            hi = min(WIDTH * SCALE, math.ceil(right - 0.5))
            start = (y * WIDTH * SCALE + lo) * 3
            PIXELS[start:start + (hi - lo) * 3] = fill * (hi - lo)


def ellipse(x, y, rx, ry, color):
    polygon([(x + rx * math.cos(i * math.tau / 64), y + ry * math.sin(i * math.tau / 64)) for i in range(64)], color)


def line(points, color=INK, width=5):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        length = math.hypot(x2 - x1, y2 - y1)
        if not length:
            continue
        dx, dy = (y2 - y1) * width / length / 2, (x1 - x2) * width / length / 2
        polygon([(x1 + dx, y1 + dy), (x2 + dx, y2 + dy), (x2 - dx, y2 - dy), (x1 - dx, y1 - dy)], color)
    for x, y in points:
        ellipse(x, y, width / 2, width / 2, color)


def shape(points, color, width=6):
    polygon(points, color)
    line(points + [points[0]], INK, width)


def oval(x, y, rx, ry, color, border=6):
    ellipse(x, y, rx, ry, INK)
    ellipse(x, y, rx - border, ry - border, color)


def curve(points, color=INK, width=5):
    # A compact Catmull-Rom path, passing through the supplied control points.
    controls = [points[0]] + points + [points[-1]]
    result = []
    for i in range(1, len(controls) - 2):
        a, b, c, d = controls[i - 1:i + 3]
        for j in range(13):
            t = j / 12
            result.append(tuple(0.5 * (2*b[k] + (-a[k]+c[k])*t + (2*a[k]-5*b[k]+4*c[k]-d[k])*t*t + (-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in (0, 1)))
    line(result, color, width)


def fluff(x, y, size=30):
    # One outlined cloud silhouette rather than overlapping outlined circles.
    points = []
    for i in range(96):
        a = math.tau * i / 96
        r = size * (0.87 + 0.12 * math.cos(7 * a) + 0.04 * math.sin(3 * a))
        points.append((x + r * math.cos(a), y + r * 0.7 * math.sin(a)))
    shape(points, FLUFF_SHADE, 3)
    ellipse(x - size * 0.09, y - size * 0.10, size * 0.66, size * 0.40, WHITE)


def background():
    polygon([(0, 0), (1024, 0), (1024, 1024), (0, 1024)], WALL)
    ellipse(512, 412, 400, 350, '#f8e9cc')
    polygon([(0, 754), (1024, 754), (1024, 1024), (0, 1024)], FLOOR)
    line([(0, 754), (1024, 754)], '#a7775c', 6)
    line([(0, 774), (1024, 774)], '#e5b78d', 8)
    ellipse(515, 884, 421, 67, '#b78262')


def sofa():
    shape([(135, 786), (181, 786), (168, 899), (138, 899)], INK)
    shape([(844, 786), (885, 786), (882, 899), (852, 899)], INK)
    oval(512, 529, 421, 280, TEAL_DARK, 8)
    # The two unbroken side cushions frame the destroyed central seat.
    for x in (290, 734):
        shape([(x-113, 379), (x-102, 354), (x+95, 354), (x+114, 379), (x+114, 646), (x-114, 646)], TEAL_LIGHT, 7)
        curve([(x-87, 393), (x-90, 516), (x-86, 592)], '#6ca39a', 3)
    shape([(117, 650), (907, 650), (913, 834), (888, 857), (138, 857), (111, 831)], TEAL, 8)
    line([(147, 816), (878, 816)], TEAL_DARK, 5)
    for x in (120, 904):
        oval(x, 644, 61, 151, TEAL, 8)
        curve([(x-20, 554), (x-27, 660), (x-16, 745)], TEAL_LIGHT, 9)
    for x in (278, 746):
        shape([(x-100, 660), (x+99, 660), (x+111, 748), (x+94, 775), (x-94, 775), (x-112, 750)], TEAL_LIGHT, 6)
        line([(x-87, 754), (x+86, 754)], TEAL_DARK, 3)


def cushion_burst():
    # Large jagged cavity and folded fabric expose the broken seam.
    shape([(351, 660), (396, 633), (628, 633), (676, 665), (692, 778), (647, 810), (375, 809), (332, 774)], TEAL_LIGHT, 7)
    shape([(354, 686), (392, 701), (410, 671), (445, 694), (479, 670), (518, 694), (555, 668), (592, 697), (627, 675), (663, 700), (652, 768), (609, 784), (564, 770), (516, 789), (471, 769), (429, 787), (389, 767), (355, 779)], '#142f36', 6)
    shape([(348, 754), (398, 766), (432, 786), (481, 771), (511, 796), (552, 777), (605, 787), (666, 757), (649, 804), (378, 803)], TEAL, 4)
    for x, y in [(371, 711), (415, 692), (457, 693), (557, 692), (609, 699), (650, 717)]:
        curve([(x-7, y+7), (x-13, y-10), (x+1, y-18), (x+7, y-6)], CREAM, 3)
    for x, y, s in [(340,658,59),(373,600,62),(343,543,43),(403,559,49),(646,555,53),(690,601,59),(679,654,67),(375,732,51),(425,757,47),(604,752,53),(655,739,47)]:
        fluff(x, y, s)


def dog_body():
    # Broad seated hips, high chest, upright spine: a tiny royal portrait.
    oval(513, 626, 131, 136, GOLD, 7)
    shape([(448, 435), (567, 427), (601, 486), (615, 613), (588, 723), (435, 723), (407, 626), (419, 501)], GOLD, 7)
    shape([(465, 455), (541, 454), (572, 506), (557, 540), (568, 564), (543, 558), (552, 589), (521, 580), (506, 612), (493, 587), (473, 600), (472, 569), (447, 576), (455, 541), (440, 519)], CREAM, 0)
    oval(425, 680, 48, 64, AMBER, 5)
    oval(595, 679, 48, 65, AMBER, 5)
    shape([(456, 557), (485, 565), (482, 718), (473, 747), (432, 747), (426, 730), (443, 703)], HONEY, 6)
    oval(452, 742, 38, 22, HONEY, 5)
    line([(444,741),(442,751)], AMBER, 3)
    line([(458,741),(457,753)], AMBER, 3)


def exposed_seam():
    # Foreground tear stays readable below the seated dog.
    shape([(366, 778), (411, 784), (446, 774), (480, 790), (516, 779), (551, 792), (591, 775), (642, 780), (635, 815), (592, 807), (555, 822), (514, 809), (472, 819), (430, 802), (382, 812)], '#142f36', 5)
    line([(379, 815), (429, 806), (472, 824), (514, 814), (555, 827), (596, 812), (638, 819)], TEAL_LIGHT, 5)
    for x, y in [(394, 790), (448, 796), (494, 805), (548, 806), (604, 793)]:
        curve([(x-7, y+9), (x-10, y-8), (x+2, y-13), (x+9, y-4)], CREAM, 3)
    fluff(424, 795, 23)
    fluff(570, 797, 28)
    fluff(526, 831, 19)
    fluff(496, 855, 13)


def paw():
    # Surviving folded corner provides a royal armrest beneath the paw.
    shape([(586, 711), (642, 697), (674, 721), (655, 750), (593, 738)], TEAL_LIGHT, 5)
    line([(604, 730), (650, 721), (662, 725)], '#83b4a6', 3)
    shape([(546, 552), (575, 557), (583, 647), (605, 672), (632, 676), (646, 693), (639, 711), (602, 717), (574, 704), (552, 677)], HONEY, 6)
    curve([(614,692),(619,702),(618,710)], AMBER, 3)
    curve([(628,689),(632,697),(631,706)], AMBER, 3)


def head_face():
    oval(506, 375, 111, 119, HONEY, 7)
    # Long retriever ears, with their dark inner folds.
    shape([(421, 302), (398, 320), (385, 370), (388, 440), (411, 481), (435, 472), (449, 426), (440, 342)], GOLD, 7)
    curve([(411,337),(404,396),(418,449)], AMBER, 5)
    shape([(583, 302), (610, 329), (622, 378), (612, 446), (589, 472), (573, 451), (565, 390)], GOLD, 7)
    curve([(596,342),(604,390),(589,440)], AMBER, 5)
    # High cheek and elevated muzzle, aimed away from the evidence.
    oval(519, 409, 79, 55, CREAM, 5)
    ellipse(517, 382, 53, 24, HONEY)
    # Narrow eyes glance right, not down at the ruined cushion.
    for x, y in [(467,354),(552,350)]:
        oval(x, y, 25, 13, WHITE, 3)
        ellipse(x+11, y+1, 7, 9, INK)
        polygon([(x-26,y-18),(x+26,y-18),(x+26,y),(x-26,y-3)], HONEY)
        line([(x-24,y-3),(x+24,y)], INK, 5)
    curve([(443,326),(463,321),(484,327)], INK, 5)
    curve([(532,311),(550,302),(569,307)], INK, 6)
    shape([(495,383),(531,379),(541,389),(523,406),(510,405)], INK, 4)
    line([(520,405),(521,422)], INK, 4)
    line([(480,430),(555,425)], INK, 5)
    line([(492,458),(535,460)], AMBER, 3)
    fluff(476, 267, 24)
    fluff(533, 385, 13)


def scattered_fluff():
    for x,y,s in [(234,846,43),(280,866,49),(326,882,31),(700,855,52),(753,874,60),(814,865,40),(406,907,23),(367,940,15),(319,968,11),(608,899,19),(650,932,13)]:
        fluff(x,y,s)
    for x,y,s in [(278,489,18),(322,410,15),(363,307,12),(685,359,18),(737,455,24),(755,573,13),(266,682,13),(725,752,17)]:
        fluff(x,y,s)
    for points in [[(276,522),(268,538)],[(733,489),(740,506)],[(682,391),(677,405)]]:
        line(points, '#ab967b', 3)


def save_png(path):
    assert WIDTH == HEIGHT == 1024
    raw = bytearray()
    stride = WIDTH * SCALE * 3
    for y in range(HEIGHT):
        raw.append(0)
        for x in range(WIDTH):
            p = (y * SCALE * WIDTH * SCALE + x * SCALE) * 3
            for c in range(3):
                raw.append((PIXELS[p+c] + PIXELS[p+3+c] + PIXELS[p+stride+c] + PIXELS[p+stride+3+c]) // 4)
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', WIDTH, HEIGHT, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    assert len(data) <= 1048576
    with open(path, 'wb') as file:
        file.write(data)


def main():
    background()
    sofa()
    cushion_burst()
    dog_body()
    exposed_seam()
    paw()
    head_face()
    scattered_fluff()
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output_dir, exist_ok=True)
    save_png(os.path.join(output_dir, 'entry.png'))


if __name__ == '__main__':
    main()
