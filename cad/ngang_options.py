"""10 phương án CẦU THANG NGANG NHÀ (chủ nhà, 2026-11-28), mỗi phương án vẽ cả TRỆT + LẦU 1.

Yêu cầu: thang chạy ngang nhà, bậc đầu ở nửa trái phòng khách, đi lên về phía tường phải; phòng đọc sách là phòng
riêng giáp ban công (mặt tiền Lầu 1); mặt hậu trệt vẫn có cửa thoát hiểm. Bỏ qua bản 3D (index.html / pa6.html).
Giữ: WC quay ngang, hành lang rộng bằng vế thang (1,0 m), không giếng trời riêng (chỉ kính mái trên lỗ thang).

Thang vẽ tay (arch_stair không có bậc xoay / thang 3 vế), 20 bậc, mặt bậc 260, vế 1000:
  U2  2 vế ngang 10 + 10, chiếu nghỉ sát tường phải          x 1250..4800, sâu 2,1 m
  UW  2 vế ngang 7 + 7, 5 bậc xoay 180° sát tường phải         x 2000..4800, sâu 2,1 m
  L   vế ngang 11 bậc → chiếu nghỉ góc → vế dọc 9 bậc ra sau  x 1200..4800, sâu 3,08 m
  LW  vế ngang 10 → 3 bậc xoay góc → vế dọc 6 ra sau          x 1200..4800, sâu 2,56 m
  U3  vế ngang 7 → chiếu nghỉ → vế dọc 4 → chiếu nghỉ → vế ngang 6 về trái, giữa là giếng thang thông tầng
Lầu 1 → tum (cao 3400 = 20 x 170) chồng đúng vị trí thang trệt.

Ra: cad/out/ngang/PA<n>_tret.dxf|png, PA<n>_lau1.dxf|png, PA<n>.png (2 tầng + thuyết minh), ngang_so_sanh.png.
Chạy:  ~/.local/pipx/venvs/autocad-mcp-pro/bin/python cad/ngang_options.py [PA1 PA2 ...]
"""
import asyncio
import math
import os
import sys
import textwrap

from floor1_options import balcony
from mcp_call import session
from plan_common import (DOOR, GLASS, GLASS_DOOR, HIGH_WINDOW, OUT, WINDOW, Walls, back, checked, draw, front,
                         render_png)
from tret_options import SHOPFRONT, yard

OUT_N = os.path.join(OUT, "ngang")
G, W, X_R = 260, 1000, 4800
CUT = 8                # Trệt: 8 mặt bậc đầu (cao <= 1,44 m) dưới mặt cắt vẽ nét liền, phần trên nét đứt
NW = 1150              # bề ngang cột thuyết minh trong PA<n>.png (px)
BAL = 1600             # PA7: ban công lầu 1 / sân thượng tum sâu 1,6 m (chủ nhà 2026-11-28), 2 trụ đỡ ở góc ngoài
FONT = "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
FONT_B = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
REGION = (-1400, -6300, 5700, 16900)       # cùng khung cho 2 tầng -> cùng tỉ lệ khi ghép

# Kích thước catalogue (dọc tường, sâu vào phòng) - arch_catalogue_list
SIZE = {"double_bed": (1600, 2000), "wardrobe": (1200, 600), "sofa_3_seat": (2200, 900), "armchair": (900, 900),
        "chair": (450, 450), "dining_table_4": (1400, 1700), "desk": (1400, 700), "kitchen_counter": (2400, 600),
        "fridge": (600, 650), "bookshelf": (800, 300), "nightstand": (500, 400), "coffee_table": (1100, 600),
        "wc": (380, 700), "wall_basin": (550, 450), "shower_tray": (900, 900), "single_bed": (900, 2000),
        "washing_machine": (600, 600), "kitchen_sink": (1000, 500)}


def put(name, x0, y0, side):
    """Đồ đặt theo hình bao: (x0, y0) = góc nhỏ nhất; side = tường tựa lưng: S (y nhỏ), N (y lớn), W (trái), E (phải)."""
    w, d = SIZE[name]
    return {"S": (name, x0, y0, 0), "N": (name, x0 + w, y0 + d, 180),
            "W": (name, x0, y0 + w, -90), "E": (name, x0 + d, y0, 90)}[side]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def treads(x0, y0, x1, y1, n, axis):
    if axis == "x":
        s = (x1 - x0) / n
        return [rect(x0 + k * s, y0, x0 + (k + 1) * s, y1) for k in range(n)]
    s = (y1 - y0) / n
    return [rect(x0, y0 + k * s, x1, y0 + (k + 1) * s) for k in range(n)]


def arrow(path):
    (xa, ya), (xb, yb) = path[-2], path[-1]
    d = math.hypot(xb - xa, yb - ya)
    ux, uy = (xb - xa) / d, (yb - ya) / d
    return [(xb - 220 * ux + 110 * uy, yb - 220 * uy - 110 * ux), (xb, yb),
            (xb - 220 * ux - 110 * uy, yb - 220 * uy + 110 * ux)]


def fan(c, angles, box):
    """Bậc xoay quanh tâm c, chia theo các góc (độ), cắt theo hình chữ nhật box = (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    cx, cy = c

    def hit(a):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        ts = [t for t in ((x1 - cx) / ca if ca > 1e-9 else None, (x0 - cx) / ca if ca < -1e-9 else None,
                          (y1 - cy) / sa if sa > 1e-9 else None, (y0 - cy) / sa if sa < -1e-9 else None) if t]
        t = min(t for t in ts if t > 0)
        return (round(cx + t * ca), round(cy + t * sa))

    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    polys = []
    for a0, a1 in zip(angles, angles[1:]):
        mid = [p for p in corners
               if a0 < math.degrees(math.atan2(p[1] - cy, p[0] - cx)) < a1]
        mid.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
        polys.append([c, hit(a0)] + mid + [hit(a1)])
    return polys


def arc(c, r, a0, a1, n=7):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


# ------------------------------------------------------------------ các kiểu thang
# Mỗi hàm trả về: polys (mặt bậc, chiếu nghỉ, vách giữa), walk (đường đi lên), up / down (chỗ đặt chữ LÊN / XUỐNG),
# rails (lan can quanh lỗ thang ở Lầu 1), well (giếng thang thông tầng), y1 (mép sau thang), desc.

def m(v):
    return f"{v / 1000:.2f}".replace(".", ",")


def U2(y0, x0=1250):
    xl, ys = x0 + 9 * G, y0 + W                    # mép chiếu nghỉ 3590, mép trước vách giữa
    yb = ys + 100 + W
    xm = (xl + X_R) / 2
    return {"polys": treads(x0, y0, xl, ys, 9, "x") + [rect(xl, y0, X_R, yb), rect(x0, ys, xl, ys + 100)]
            + treads(x0, ys + 100, xl, yb, 9, "x"),
            "walk": [(x0 + 100, y0 + 500), (xm, y0 + 500), (xm, ys + 600), (x0 + 60, ys + 600)],
            "up": (x0 - 950, y0 + 430), "down": (x0 - 950, ys + 530), "rails": [], "well": None, "y1": yb,
            "desc": f"Thang U ngang 2 vế (10 + 10 bậc), chiếu nghỉ 1,2 x 2,1 m sát tường phải; "
                    f"chiếm x {m(x0)}..4,80 m, y {m(y0)}..{m(yb)} m"}


def UW(y0, x0=2000, w=W):
    xw, ys = x0 + 7 * G, y0 + w                    # đầu ô bậc xoay; mép trước khe giữa 2 vế
    yb = ys + 100 + w
    c = (xw, ys + 50)
    return {"polys": treads(x0, y0, xw, ys, 7, "x") + fan(c, [-90, -54, -18, 18, 54, 90], (xw, y0, X_R, yb))
            + [rect(x0, ys, xw, ys + 100)] + treads(x0, ys + 100, xw, yb, 7, "x"),
            "walk": [(x0 + 100, y0 + w / 2)] + arc(c, w / 2 + 50, -90, 90) + [(x0 + 60, ys + 100 + w / 2)],
            "up": (x0 - 950, y0 + 430), "down": (x0 - 950, ys + 530), "rails": [], "well": None, "y1": yb,
            "desc": f"Thang U ngang 2 vế 7 + 7 bậc + 5 bậc xoay 180° sát tường phải (không chiếu nghỉ), vế rộng "
                    f"{m(w)} m; chiếm x {m(x0)}..4,80 m, y {m(y0)}..{m(yb)} m"}


def L(y0, x0=1200):
    ys, ye = y0 + W, y0 + W + 8 * G
    return {"polys": treads(x0, y0, 3800, ys, 10, "x") + [rect(3800, y0, X_R, ys)] + treads(3800, ys, X_R, ye, 8, "y"),
            "walk": [(x0 + 100, y0 + 500), (4300, y0 + 500), (4300, ye - 60)],
            "up": (x0 - 950, y0 + 430), "down": (3900, ye + 330), "well": None, "y1": ye,
            "rails": [rect(x0 + 260, ys - 40, 3800, ys), rect(3800, ys, 3840, ye)],
            "desc": f"Thang L: vế ngang 11 bậc → chiếu nghỉ góc 1 x 1 m → vế dọc 9 bậc theo tường phải ra sau; "
                    f"chiếm x {m(x0)}..4,80 m, y {m(y0)}..{m(ye)} m"}


def LW(y0, x0=1200):
    ys, ye = y0 + W, y0 + W + 6 * G
    return {"polys": treads(x0, y0, 3800, ys, 10, "x") + fan((3800, ys), [-90, -60, -30, 0], (3800, y0, X_R, ys))
            + treads(3800, ys, X_R, ye, 6, "y"),
            "walk": [(x0 + 100, y0 + 500)] + arc((3800, ys), 500, -90, 0, 5) + [(4300, ye - 60)],
            "up": (x0 - 950, y0 + 430), "down": (3900, ye + 330), "well": None, "y1": ye,
            "rails": [rect(x0 + 260, ys - 40, 3800, ys), rect(3800, ys, 3840, ye)],
            "desc": f"Thang L bậc xoay: vế ngang 10 bậc → 3 bậc xoay ở góc → vế dọc 7 bậc theo tường phải ra sau; "
                    f"chiếm x {m(x0)}..4,80 m, y {m(y0)}..{m(ye)} m"}


def U3(y0, x0=1980):
    y1, y2, y3 = y0 + W, y0 + W + 4 * G, y0 + 2 * W + 4 * G
    x3 = 3800 - 6 * G                              # 2240: đầu vế 3
    return {"polys": treads(x0, y0, 3800, y1, 7, "x") + [rect(3800, y0, X_R, y1)] + treads(3800, y1, X_R, y2, 4, "y")
            + [rect(3800, y2, X_R, y3)] + treads(x3, y2, 3800, y3, 6, "x"),
            "walk": [(x0 + 100, y0 + 500), (4300, y0 + 500), (4300, y2 + 500), (x3 + 60, y2 + 500)],
            "up": (x0 - 950, y0 + 430), "down": (x0 - 950, y2 + 530), "y1": y3,
            "rails": [rect(x0 + 260, y1 - 40, 3800, y1), rect(3760, y1, 3800, y2), rect(x3, y2, 3800, y2 + 40),
                      rect(x3, y1, x3 + 40, y2)],
            "well": (x3 + 40, y1, 3760, y2),
            "desc": f"Thang 3 vế quanh giếng: vế ngang 8 bậc → chiếu nghỉ → vế dọc 5 bậc → chiếu nghỉ → vế ngang "
                    f"7 bậc quay về trái; giếng thang 1,5 x 1,0 m thông từ kính mái xuống trệt; "
                    f"chiếm x {m(x0)}..4,80 m, y {m(y0)}..{m(y3)} m"}


# ------------------------------------------------------------------ cụm dùng lại
def living(c):
    """Sofa 3 chỗ sát tường trái căn giữa y = c, bàn trà, kệ TV sát tường phải."""
    return [put("sofa_3_seat", 200, c - 1100, "W"), put("coffee_table", 1500, c - 550, "W"),
            put("bookshelf", 4500, c - 400, "E")]


def kitchen_e(y):
    """Bếp chữ I sát tường phải từ y, tủ lạnh nối tiếp."""
    return [put("kitchen_counter", 4200, y, "E"), put("fridge", 4150, y + 2400, "E")]


def bed_e(c, x1=X_R, stands=True):
    """Giường đôi đầu sát tường phải, căn giữa y = c."""
    out = [put("double_bed", x1 - 2000, c - 800, "E")]
    if stands:
        out += [put("nightstand", x1 - 400, c - 1300, "E"), put("nightstand", x1 - 400, c + 800, "E")]
    return out


def wc_fix(x0, x1, y1, shower="E"):
    """Lavabo - bồn cầu - tắm đứng dọc tường y1 (phía sau) của WC ngang."""
    if shower == "E":
        return [put("wall_basin", x0 + 150, y1 - 450, "N"), put("wc", x0 + 1000, y1 - 700, "N"),
                put("shower_tray", x1 - 900, y1 - 900, "N")]
    return [put("shower_tray", x0, y1 - 900, "N"), put("wc", x0 + 1250, y1 - 700, "N"),
            put("wall_basin", x0 + 1900, y1 - 450, "N")]


def reading_big(w, y):
    """Lầu 1: phòng đọc hết bề ngang từ mặt tiền tới vách y (cửa ở góc sau trái, ra sảnh cạnh chân thang)."""
    w.add("DOC", (100, y), (4900, y)).op("DOC", 250, 1150, "D1", DOOR)
    ops = [front(500, 3000, "C1", WINDOW), front(3300, 4500, "C2", GLASS_DOOR)]
    furn = [put("desk", 600, 200, "S"), put("chair", 1100, 950, "S"),
            put("bookshelf", 4500, 1400, "E"), put("bookshelf", 4500, 2200, "E"), put("bookshelf", 4500, 3000, "E")]
    if y - 200 >= 3800:                             # đủ sâu: sofa đọc sách / ngủ khách + bàn trà
        furn += [put("sofa_3_seat", 200, 1300, "W"), put("coffee_table", 1500, 1850, "W"),
                 put("armchair", 2600, y - 1000, "N")]
    else:
        furn += [put("armchair", 2600, y - 1000, "N")]
    return ops, furn


def reading_front(w, y, y_pn):
    """Lầu 1: phòng đọc hết ngang (mặt tiền..y) + PN2 dải phải x 1300..4800 (y..y_pn) + hành lang trái 1 m.
    y_pn = vách sau PN2 = mép trước lỗ thang (ô kính cao lấy sáng giếng thang)."""
    (w.add("DOC", (100, y), (4900, y)).op("DOC", 250, 1150, "D1", DOOR)
     .add("COR2", (1250, y), (1250, y_pn)).op("COR2", y + 100, y + 900, "D2", DOOR)
     .add("PN2B", (1250, y_pn), (4900, y_pn)).op("PN2B", 1500, 4600, "K1", HIGH_WINDOW))
    ops = [front(500, 3000, "C1", WINDOW), front(3300, 4500, "C2", GLASS_DOOR)]
    c = (y + y_pn) // 2
    furn = [put("desk", 600, 200, "S"), put("chair", 1100, 950, "S"), put("bookshelf", 4500, 600, "E"),
            put("bookshelf", 4500, 1400, "E"), put("armchair", 2600, y - 1000, "N")]
    furn += bed_e(c, stands=y_pn - y - 100 >= 2600) + [put("wardrobe", 1300, y_pn - 1250, "W")]
    return ops, furn, [("PHÒNG NGỦ 2", (1450, y_pn - 1500))]


def bz_window(w, y, level, glass=False):
    """Khối sau: hành lang trái x 200..1200 chạy ra mặt hậu | WC ngang 3,5 x 1,4 m | PN có cửa sổ mặt hậu.
    Trệt: cuối hành lang là CỬA THOÁT HIỂM; Lầu 1: cửa sổ."""
    yp = y + 1500
    (w.add("COR", (1250, y), (1250, 14900)).op("COR", y + 150, y + 850, "DW", DOOR)
     .op("COR", yp + 150, yp + 950, "DP", DOOR)
     .add("WCF", (1250, y), (4900, y)).op("WCF", 2900, 3700, "KW", HIGH_WINDOW)
     .add("PNF", (1250, yp), (4900, yp)))
    if glass:
        w.op("PNF", 1500, 4600, "KP", HIGH_WINDOW)
    pn = "PHÒNG NGỦ 1" if level == 0 else "PHÒNG NGỦ 3"
    ops = [back(1700, 4400, "SP", WINDOW), back(300, 1100, "DX", DOOR) if level == 0 else back(300, 1100, "SX", WINDOW)]
    c = (yp + 14800) // 2 + 100
    furn = wc_fix(1300, 4800, yp - 50) + bed_e(c) + [put("wardrobe", 1300, 14800 - 1300, "W")]
    labels = [("H.LANG", (300, yp + 1700))] + ([("THOÁT HIỂM", (280, 14150))] if level == 0 else [])
    return ops, [("WC", (2700, y + 1300)), (pn, (1450, 13350))], furn, labels


def bz_pn(w, y, level, right=False):
    """Khối sau không WC: hành lang 1 m ra mặt hậu + PN có cửa sổ mặt hậu (WC nằm chỗ khác).
    right=False: hành lang trái, PN dải phải; right=True: PN dải trái, hành lang + cửa thoát hiểm bên phải."""
    xc = 3750 if right else 1250
    (w.add("COR", (xc, y), (xc, 14900)).op("COR", y + 150, y + 950, "DP", DOOR)
     .add("PNF", (100, y) if right else (1250, y), (3750, y) if right else (4900, y)))
    pn = "PHÒNG NGỦ 1" if level == 0 else "PHÒNG NGỦ 3"
    xd = (3900, 4700) if right else (300, 1100)
    ops = [back(600, 3300, "SP", WINDOW) if right else back(1700, 4400, "SP", WINDOW),
           back(*xd, "DX", DOOR) if level == 0 else back(*xd, "SX", WINDOW)]
    c = (y + 14800) // 2 + 100
    if right:
        furn = [put("double_bed", 200, c - 800, "W"), put("nightstand", 200, c - 1300, "W"),
                put("nightstand", 200, c + 800, "W"), put("wardrobe", 3100, 14800 - 1300, "E")]
    else:
        furn = bed_e(c) + [put("wardrobe", 1300, 14800 - 1300, "W")]
    xl = 3850 if right else 300
    labels = [("H.LANG", (xl, y + 1700))] + ([("THOÁT HIỂM", (xl - 20, 14150))] if level == 0 else [])
    return ops, [(pn, (700, 14550) if right else (1450, 13350))], furn, labels


def bz_san(w, y, level, glass=False):
    """Khối sau kiểu đã chọn 2026-11-13: PN dải phải x 1300..4800 tới y 13700 (không cửa sổ trực tiếp, ô kính cao),
    hành lang trái 1 m; 1 m cuối: WC ngang 2,5 x 1,0 m sau PN + (trệt) sân rửa chân có CỬA THOÁT HIỂM."""
    (w.add("COR", (1250, y), (1250, 13750)).op("COR", y + 150, y + 950, "DP", DOOR)
     .add("PNF", (1250, y), (4900, y))
     .add("PNB", (1250, 13750), (4900, 13750)).op("PNB", 1400, 2150, "KP", HIGH_WINDOW)
     .add("WCL", (2250, 13750), (2250, 14900)).op("WCL", 13850, 14550, "DW", DOOR))
    if glass:
        w.op("PNF", 1500, 4600, "KQ", HIGH_WINDOW)
    pn = "PHÒNG NGỦ 1" if level == 0 else "PHÒNG NGỦ 3"
    ops = [back(3300, 3900, "SW", HIGH_WINDOW),
           back(400, 1200, "DX", DOOR) if level == 0 else back(400, 2050, "SX", WINDOW)]
    c = (y + 13700) // 2 + 100
    furn = ([put("shower_tray", 3000, 13900, "N"), put("wc", 4100, 13820, "E"), put("wall_basin", 4050, 14350, "N")]
            + bed_e(c) + [put("wardrobe", 1300, 13700 - 1300, "W")])
    labels = [("H.LANG", (300, y + 1700))]
    labels += [("SÂN RỬA CHÂN", (300, 14350)), ("THOÁT HIỂM", (300, 14050))] if level == 0 else []
    return ops, [(pn, (1450, 12250)), ("WC", (2400, 14600))], furn, labels


def kho_u2(w, y0, door=True):
    """Trệt, thang U2: tường đỡ giữa 2 vế + kho dưới vế 2 và chiếu nghỉ, cửa từ lối đi trái (chỗ cao ~3,4 m)."""
    w.add("SP", (1250, y0 + 1050), (4900, y0 + 1050)).add("KL", (1250, y0 + 1050), (1250, y0 + 2150))
    if door:
        w.op("KL", y0 + 1200, y0 + 1900, "DK", DOOR)
    return [("KHO", (1450, y0 + 1850))]


# ------------------------------------------------------------------ phương án
OPTIONS = {}


def option(oid, title, stair, idea, pros, cons, tret, lau1):
    OPTIONS[oid] = {"title": f"{oid} - {title}", "stair": stair, "idea": idea, "pros": pros, "cons": cons,
                    "tret": tret, "lau1": lau1}


def floor(walls, openings, rooms, furniture, labels=(), outlines=(), voids=()):
    return {"walls": walls.walls, "openings": walls.openings + openings, "rooms": rooms, "furniture": furniture,
            "labels": list(labels), "outlines": list(outlines), "voids": list(voids)}


# ---- PA1: U2 giữa nhà, phòng đọc 20 m², khối sau có cửa sổ
S = U2(4700)
w = Walls()
k = kho_u2(w, 4700)
w.add("STB", (1250, 6850), (4900, 6850))
ops, rooms, furn, lab = bz_window(w, 10150, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (2300, 4350))] + k + rooms,
          living(2300) + kitchen_e(6950) + [put("dining_table_4", 1900, 7600, "S")] + furn,
          lab + [("BẾP + ĂN", (1600, 9900))])
w = Walls()
ops1, f1 = reading_big(w, 4650)
w.add("STB", (1250, 6850), (4900, 6850)).op("STB", 1500, 4600, "K1", HIGH_WINDOW)
w.add("PN2L", (1250, 6850), (1250, 10150)).op("PN2L", 7000, 7800, "D2", DOOR)
ops, rooms, furn, lab = bz_window(w, 10150, 1)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 4350)), ("SẢNH + THANG", (250, 8200)),
                           ("PHÒNG NGỦ 2", (1450, 8500))] + rooms,
           f1 + bed_e(8500) + [put("wardrobe", 1300, 8650, "W")] + furn, lab)
option("PA1", "THANG U NGANG GIỮA NHÀ, PHÒNG ĐỌC LỚN 20 M²", S,
       "Trệt: khách | thang U ngang làm vách ngăn khách - bếp (kho gầm thang) | bếp + ăn | WC ngang | PN1 có cửa sổ "
       "sau, hành lang trái ra cửa thoát hiểm. Lầu 1: phòng đọc hết mặt tiền + ban công | sảnh thang | PN2 | WC | PN3.",
       ["Thang ngang chặn tầm nhìn từ cửa vào bếp: khách - bếp tách bạch, không cần vách",
        "Phòng đọc ~20 m² riêng biệt, cửa kính ra ban công, đủ chỗ sofa đọc sách / ngủ khách",
        "Hành lang 1 m thẳng một đường dọc tường trái ở cả 2 tầng; WC 2 tầng chồng đúng nhau",
        "PN1, PN3 có cửa sổ mặt hậu; kho 3,5 m² dưới vế 2 (cao tới 3,4 m)"],
       ["PN2 không có cửa sổ trực tiếp (ô kính cao lấy sáng giếng thang)",
        "Bếp + ăn ở giữa nhà, tối, cần hút mùi mạnh", "Gầm vế 1 thấp, chỉ làm tủ thấp phía phòng khách"],
       T, L1)

# ---- PA2: như PA1 nhưng khối sau kiểu sân rửa chân (đã chọn trước đây)
S = U2(4700)
w = Walls()
k = kho_u2(w, 4700)
w.add("STB", (1250, 6850), (4900, 6850))
ops, rooms, furn, lab = bz_san(w, 10150, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (2300, 4350))] + k + rooms,
          living(2300) + kitchen_e(6950) + [put("dining_table_4", 1900, 7600, "S")] + furn,
          lab + [("BẾP + ĂN", (1600, 9900))])
w = Walls()
ops1, f1 = reading_big(w, 4650)
w.add("STB", (1250, 6850), (4900, 6850)).op("STB", 1500, 4600, "K1", HIGH_WINDOW)
w.add("PN2L", (1250, 6850), (1250, 10150)).op("PN2L", 7000, 7800, "D2", DOOR)
ops, rooms, furn, lab = bz_san(w, 10150, 1)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 4350)), ("SẢNH + THANG", (250, 8200)),
                           ("PHÒNG NGỦ 2", (1450, 8500))] + rooms,
           f1 + bed_e(8500) + [put("wardrobe", 1300, 8650, "W")] + furn, lab)
option("PA2", "THANG U NGANG GIỮA NHÀ + KHỐI SAU SÂN RỬA CHÂN", S,
       "Giống PA1 phía trước. Khối sau theo kiểu đã chọn: PN dải phải sát mặt hậu 1 m, WC ngang 2,5 x 1,0 m "
       "sau PN, trệt có sân rửa chân + cửa thoát hiểm, lầu 1 cuối hành lang có cửa sổ.",
       ["Phòng đọc ~20 m² riêng, ra ban công", "PN1 / PN3 rộng hơn PA1 (3,5 x 3,5 m)",
        "Vào nhà từ cửa sau rửa chân ngay ở sân, không đi qua bếp bẩn", "WC 2 tầng chồng đúng nhau"],
       ["PN1, PN2, PN3 đều không có cửa sổ trực tiếp (ô kính cao)", "WC nhỏ 2,5 x 1,0 m",
        "Bếp + ăn ở giữa nhà, tối"],
       T, L1)

# ---- PA3: U2 lùi sâu, khách + ăn trước thang, bếp sau thang; Lầu 1 phòng đọc + PN2 trước thang, PN3 master
S = U2(6000)
w = Walls()
k = kho_u2(w, 6000)
w.add("STB", (1250, 8150), (4900, 8150))
ops, rooms, furn, lab = bz_san(w, 10450, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (2300, 3300))] + k + rooms,
          living(2000) + [put("dining_table_4", 2000, 3800, "S"), put("kitchen_counter", 1300, 9800, "N"),
                          put("fridge", 4150, 9750, "E")] + furn,
          lab + [("BẾP", (2200, 9500)), ("BÀN ĂN", (3500, 5500))])
w = Walls()
ops1, f1, r2 = reading_front(w, 2850, 5950)
ops, rooms, furn, lab = bz_san(w, 8150, 1, glass=True)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 2550)), ("SẢNH + THANG", (250, 4800))] + r2 + rooms,
           f1 + furn + [put("wardrobe", 1300, 9500, "W"), put("wardrobe", 1300, 10700, "W")], lab)
option("PA3", "THANG U NGANG LÙI SÂU, KHÁCH + ĂN TRƯỚC THANG", S,
       "Trệt: khách + bàn ăn 5,8 m liền mạch nhìn ra sân | thang U ngang | bếp sau thang | PN1 + WC + sân rửa chân, "
       "cửa thoát hiểm. Lầu 1: phòng đọc hết mặt tiền + ban công | PN2 | thang | PN3 master 19 m² (tủ đồ dài) | WC.",
       ["Không gian chung phía trước dài 5,8 m, sáng nhất nhà", "Bếp khuất sau thang, mùi + bừa bộn không lộ ra khách",
        "Lầu 1 đủ 3 phòng phía trước thang: phòng đọc 12 m² + PN2 10 m²", "PN3 master rộng, tủ quần áo 2,4 m",
        "WC 2 tầng chồng đúng nhau"],
       ["Bếp tách bàn ăn bởi thang (đi vòng ~3 m qua lối trái)", "PN2, PN3 không có cửa sổ trực tiếp",
        "Bếp chỉ sâu 2,2 m"],
       T, L1)

# ---- PA4: L (vế ngang + vế dọc ra sau)
S = L(5400)
w = (Walls().add("STB", (1200, 6450), (4900, 6450))
     .add("KL", (3750, 6450), (3750, 8530))
     .add("KB", (3750, 8530), (4900, 8530)).op("KB", 3900, 4600, "DK", DOOR))
ops, rooms, furn, lab = bz_window(w, 10150, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops,
          [("KHÁCH + ĂN + BẾP", (2300, 5100)), ("KHO", (3900, 8300))] + rooms,
          living(2500) + [put("dining_table_4", 1700, 6800, "S"), put("kitchen_counter", 1300, 9500, "N"),
                          put("fridge", 3800, 9450, "N")] + furn,
          lab + [("BẾP + ĂN", (300, 9900))])
w = Walls()
ops1, f1, r2 = reading_front(w, 2650, 5350)
(w.add("WCF", (100, 9450), (3750, 9450)).op("WCF", 2900, 3600, "DW", DOOR)
 .add("WCR", (3750, 9450), (3750, 10950))
 .add("PN3F", (100, 10950), (4900, 10950)).op("PN3F", 3900, 4700, "DP", DOOR))
L1 = floor(w, ops1 + [back(1000, 3800, "SP", WINDOW)],
           [("P. ĐỌC SÁCH", (1500, 2350)), ("SINH HOẠT", (1500, 8000))] + r2
           + [("WC", (1300, 10050)), ("PHÒNG NGỦ 3", (1300, 12300))],
           f1 + wc_fix(200, 3700, 10900, shower="W") + bed_e(13200) + [put("wardrobe", 200, 13400, "W"),
                                                                       put("armchair", 300, 7200, "W"),
                                                                       put("bookshelf", 200, 8300, "W")],
           [("H.LANG", (3850, 10500))], outlines=S["rails"])
option("PA4", "THANG L: VẾ NGANG + VẾ DỌC THEO TƯỜNG PHẢI", S,
       "Trệt: khách 5,2 m | vế ngang sau khách, quẹo vế dọc ra sau (kho dưới vế dọc) | bếp + ăn | WC | PN1 cửa sổ, "
       "cửa thoát hiểm. Lầu 1: phòng đọc + ban công | PN2 | sinh hoạt cạnh vế dọc | WC | PN3 17 m².",
       ["Vế ngang 11 bậc dài, nhìn rõ từ phòng khách; chiếu nghỉ góc an toàn",
        "Lầu 1 có thêm góc sinh hoạt ~10 m² sáng nhờ kính mái trên lỗ thang", "PN3 lớn 4,6 x 3,8 m có cửa sổ",
        "Kho cao dưới vế dọc, cửa từ bếp"],
       ["Thang dài 3,1 m chiếm 2 hướng, tốn diện tích hơn U2", "PN2 nhỏ (9,1 m²) và không có cửa sổ trực tiếp",
        "WC lầu 1 chỉ chồng một phần lên WC trệt (2 trục ống)"],
       T, L1)

# ---- PA5: U3 quanh giếng thang, tiểu cảnh dưới giếng
S = U3(4700)
w = Walls()
ops, rooms, furn, lab = bz_san(w, 10750, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (300, 4350))] + rooms,
          living(2300) + [put("kitchen_counter", 4200, 7800, "E"), put("fridge", 3500, 10050, "N"),
                          put("dining_table_4", 1900, 8200, "S"),
                                             put("bookshelf", 200, 5900, "W"), put("bookshelf", 200, 6700, "W")]
          + furn,
          lab + [("TIỂU CẢNH", (2450, 6350)), ("(dưới giếng)", (2450, 6050)), ("BẾP + ĂN", (1600, 10400))],
          outlines=S["rails"])
w = Walls()
ops1, f1 = reading_big(w, 4650)
(w.add("STB", (1250, 7790), (4900, 7790)).op("STB", 2400, 4600, "K1", HIGH_WINDOW)
 .add("PN2L", (1250, 7790), (1250, 10750)).op("PN2L", 7900, 8700, "D2", DOOR))
ops, rooms, furn, lab = bz_san(w, 10750, 1)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 4350)), ("SẢNH", (300, 6400)), ("PHÒNG NGỦ 2", (1450, 9150))]
           + rooms, f1 + bed_e(9270) + [put("wardrobe", 1300, 9300, "W")] + furn, lab,
           outlines=S["rails"], voids=[S["well"]])
option("PA5", "THANG 3 VẾ QUANH GIẾNG THANG, ÁNH SÁNG XUỐNG TRỆT", S,
       "Trệt: khách | thang 3 vế ôm giếng thang 1,5 x 1,0 m (dưới giếng là tiểu cảnh) | bếp + ăn | PN1 + WC + sân "
       "rửa chân, cửa thoát hiểm. Lầu 1: phòng đọc 20 m² + ban công | sảnh nhìn xuống giếng | PN2 | PN3 | WC.",
       ["Giếng thang thông 3 tầng: kính mái rọi sáng xuống tận trệt (giữa nhà, bếp)",
        "Thang đẹp nhất, là điểm nhấn của nhà; 2 chiếu nghỉ, đi êm cho người già",
        "Dưới vế 3 và chiếu nghỉ 2 cao > 2,1 m: dùng được cho bếp, không phí",
        "Phòng đọc 20 m²; sảnh lầu 1 rộng 1,8 m nhìn xuống giếng"],
       ["Thang chiếm 3,0 m chiều sâu x 2,8 m ngang - lớn nhất các phương án",
        "Bậc đầu ở x 1,98 m (sát giữa nhà)", "Tiếng ồn, mùi bếp lên các tầng qua giếng",
        "PN1, PN2, PN3 không có cửa sổ trực tiếp"],
       T, L1)

# ---- PA6: U3 lùi sâu, khách + ăn trước
S = U3(5600)
w = Walls()
ops, rooms, furn, lab = bz_san(w, 10650, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (300, 5300))] + rooms,
          living(2000) + [put("dining_table_4", 2000, 3500, "S"), put("kitchen_counter", 4200, 7700, "E"),
                          put("fridge", 3500, 9950, "N")] + furn,
          lab + [("TIỂU CẢNH", (2450, 7250)), ("(dưới giếng)", (2450, 6950)), ("BẾP", (2000, 9700)),
                 ("BÀN ĂN", (3500, 5300))],
          outlines=S["rails"])
w = Walls()
ops1, f1, r2 = reading_front(w, 2850, 5550)
ops, rooms, furn, lab = bz_san(w, 10650, 1)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 2550)), ("SẢNH + SINH HOẠT", (1400, 9500))] + r2 + rooms,
           f1 + furn + [put("sofa_3_seat", 1400, 9700, "N"), put("bookshelf", 4500, 8800, "E")], lab,
           outlines=S["rails"], voids=[S["well"]])
option("PA6", "THANG 3 VẾ QUANH GIẾNG, LÙI SÂU, LẦU 1 CÓ SINH HOẠT", S,
       "Trệt: khách + bàn ăn 5,4 m | thang 3 vế + tiểu cảnh dưới giếng | bếp chữ I lọt dưới chiếu nghỉ 2 | PN1 + WC + sân "
       "rửa chân, cửa thoát hiểm. Lầu 1: phòng đọc + ban công | PN2 | sảnh quanh giếng | sinh hoạt | PN3 | WC.",
       ["Giếng thang mang sáng xuống bếp + bàn ăn ở trệt", "Lầu 1 có phòng đọc 12 m² + PN2 9 m² phía trước, "
        "sinh hoạt chung sau thang", "Bếp khuất sau thang, khách + ăn rộng phía trước", "WC 2 tầng chồng đúng nhau"],
       ["Thang 3 vế tốn chỗ; bậc đầu sát giữa nhà (x 1,98 m)", "PN1, PN2, PN3 không có cửa sổ trực tiếp",
        "Bếp chỉ sâu ~2 m (+ phần dưới vế 3)"],
       T, L1)

# ---- PA7: UW bậc xoay, WC dưới vế 2
S = UW(4000, 1880, 1100)        # vế 1,1 m; thang dời ra trước 0,6 m (chủ nhà 2026-11-28): y 4000..6300, bậc đầu x 1880
w = (Walls().add("SP", (1880, 5150), (3700, 5150))
     .add("WL", (1880, 5150), (1880, 6750)).op("WL", 5300, 6000, "DW", DOOR)
     .add("WB", (1880, 6750), (3700, 6750)).add("WR", (3700, 5150), (3700, 6750)))
ops, rooms, furn, lab = bz_pn(w, 10550, 0, right=True)   # PN1 dải trái (+0,6 m dư phía sau), hành lang + cửa thoát hiểm phải
COLS = [rect(0, -BAL, 220, -BAL + 300), rect(4780, -BAL, 5000, -BAL + 300)]   # 2 trụ đỡ ban công 1,6 m
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (2300, 3650)), ("WC", (2500, 6300))]
          + rooms,
          living(2300) + [put("shower_tray", 2750, 5800, "N"), put("wc", 2150, 6000, "N"),
                          put("wall_basin", 3050, 5200, "S")]
          + [put("kitchen_counter", 4200, 6350, "E"), put("dining_table_4", 1900, 7400, "S"),
             put("fridge", 200, 9850, "N"), put("kitchen_counter", 900, 9900, "N")]   # sau dãy bếp phải trống tới hành lang
          + furn,
          lab + [("BẾP + ĂN", (1600, 9700)), ("2 TRỤ ĐỠ BAN CÔNG", (2300, -1300))], outlines=COLS)
# Lầu 1: PN2 hết mặt tiền (ban công) | sảnh thang | phòng đọc giữa nhà sau vách kính suốt trần giáp giếng thang
w = Walls().add("DOC", (100, 3950), (4900, 3950)).op("DOC", 950, 1750, "D1", DOOR)
ops1 = [front(500, 3000, "C1", WINDOW), front(3300, 4500, "C2", GLASS_DOOR)]
w.add("STB", (1250, 6350), (4900, 6350)).op("STB", 1300, 4800, "VK", GLASS)
w.add("PN2L", (1250, 6350), (1250, 9950)).op("PN2L", 6500, 7300, "D2", DOOR)
ops, rooms, furn, lab = bz_window(w, 9950, 1)       # phòng đọc + 0,3 m, PN3 + 0,3 m
L1 = floor(w, ops1 + ops, [("PHÒNG NGỦ 2", (2500, 3550)), ("SẢNH + THANG", (250, 8200)),
                           ("P. ĐỌC SÁCH", (2300, 9050))] + rooms,
           [put("double_bed", 200, 1500, "W"), put("nightstand", 200, 1000, "W"), put("nightstand", 200, 3100, "W"),
            put("wardrobe", 4200, 1600, "E"),
            put("desk", 4100, 6900, "E"), put("chair", 3500, 7350, "W"), put("armchair", 1300, 7700, "W"),
            put("bookshelf", 1500, 9600, "N"), put("bookshelf", 2300, 9600, "N"), put("bookshelf", 3100, 9600, "N")]
           + furn, lab)
option("PA7", "THANG U NGANG BẬC XOAY GỌN + WC DƯỚI GẦM THANG", S,
       "Thang BTCT vế rộng 1,1 m (bản thang nghiêng, không tựa tường, giữa 2 vế để hở có lan can). Trệt: khách | thang "
       "U bậc xoay dài 2,9 m, dưới vế 2 là WC 1,7 x 1,5 m | bếp + ăn lớn 4,2 m mở thông ra thang | PN1 14,7 m² dải trái, cửa "
       "sổ sau | hành lang phải ra cửa thoát hiểm. Lầu 1: PN2 17 m² + ban công sâu 1,6 m (2 trụ đỡ ở góc, đứng trên sân trước) | "
       "sảnh | phòng đọc 12,25 m² sau vách kính suốt trần giáp giếng thang | WC | PN3. Tum: sân thượng trước | phòng thờ (bàn thờ tựa tường sau, nhìn ra mặt tiền) | sảnh + khu giặt mở ra "
       "giếng thang | sân phơi có mái lấy sáng. Các phòng có cửa đóng kín để bật điều hoà.",
       ["Thang gọn (2,9 m ngang), vế rộng 1,1 m: lối đi trái rộng 1,7 m, thoáng", "WC trệt nằm gọn dưới vế 2 (trần 2,0..3,3 m)",
        "Thang BTCT để hở: gió và ánh sáng kính mái đi từ khách qua thang tới bếp",
        "Cửa thoát hiểm ở góc sau phải: gió vào đi chéo qua bếp + bàn ăn tới thang và mặt tiền", "Bếp + ăn và PN1 trệt rộng nhất các "
        "phương án", "PN1, PN3 có cửa sổ mặt hậu; PN2 ra ban công",
        "Phòng đọc giữa nhà lấy sáng kính mái qua vách kính giếng thang, vẫn đóng kín để bật điều hoà"],
       ["5 bậc xoay: phía trong hẹp, trẻ nhỏ / người già phải đi phía tường", "Bậc đầu ở x 1,88 m (sát giữa nhà)",
        "WC trệt và WC lầu 1 không chồng nhau (2 trục ống)", "WC trệt mở ra lối đi gần phòng khách",
        "Khách + bếp trệt thông lên sảnh lầu 1 qua lỗ thang: điều hoà khu này hao hơn phòng kín",
        "Phòng đọc không có cửa sổ ra ngoài: sáng gián tiếp qua giếng thang, thông gió nhờ điều hoà / quạt hút"],
       T, L1)
# Tum (chủ nhà chọn PA7, 2026-11-28): sân thượng trước | phòng thờ | sảnh + khu giặt mở (không vách) | sân phơi.
# Phần có mái y 400..8650 (dời ra trước 0,6 m theo thang); trước và sau là sân trên mái, lan can 1,0 / 1,1 m.
w = Walls().add("THO", (100, 3950), (4900, 3950)).op("THO", 250, 1150, "D1", DOOR)
w.walls[0] = {"id": "EXT", "axis": [[100, 0], [100, 14900], [4900, 14900], [4900, 0]], "thickness": 200,
              "closed": False, "material": "brick"}       # mặt tiền tum hở: sân thượng nối liền ra mái ban công
w.walls += [{"id": "TF", "axis": [[100, 500], [4900, 500]], "thickness": 200, "material": "brick"},
            {"id": "TB", "axis": [[100, 8550], [4900, 8550]], "thickness": 200, "material": "brick"}]
w.openings += [{"id": "C1", "tag": "C1", "wall": "TF", "offset": 1200, "width": 2400, **GLASS_DOOR},
               {"id": "S1", "tag": "S1", "wall": "TB", "offset": 400, "width": 1800, "kind": "window", "sill": 1000,
                "height": 1000},
               {"id": "D2", "tag": "D2", "wall": "TB", "offset": 2600, "width": 800, **DOOR}]   # cửa ra sân phơi, tránh tủ giặt
OPTIONS["PA7"]["tum"] = floor(
    w, [], [("PHÒNG THỜ", (300, 2100)), ("SẢNH + KHU GIẶT", (300, 8200)), ("SÂN PHƠI", (300, 14500))],
    [put("desk", 2200, 3200, "N"), put("washing_machine", 4200, 6500, "E"), put("kitchen_sink", 4300, 7200, "E")],
    [("BÀN THỜ", (2350, 2950)), ("MÁY GIẶT + SẤY", (2700, 6800)),
     ("CHẬU GIẶT", (3200, 7600)), ("DÂY PHƠI (mái lấy sáng)", (1400, 12950)), ("LAN CAN 1,1 m", (1700, 14550))],
    outlines=[rect(1840, 4000, 1880, 5100), rect(1880, 6300, 4800, 6340)]      # lan can quanh lỗ thang (không tường)
    + [rect(400, yy, 4600, yy + 20) for yy in (11500, 12500, 13500)])
OPTIONS["PA7"]["sites"] = {"lau1": lambda call: deck(call, "BAN CÔNG", COLS), "tum": lambda call: deck(call, "SÂN THƯỢNG TRƯỚC")}

# ---- PA8: LW (L bậc xoay), bếp lọt dưới vế dọc
S = LW(5400)
w = Walls().add("STB", (1200, 6450), (3750, 6450))
ops, rooms, furn, lab = bz_window(w, 9000, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops, [("KHÁCH + ĂN + BẾP", (2300, 5100))] + rooms,
          living(2500) + [put("kitchen_counter", 4200, 6450, "E"), put("fridge", 3500, 8300, "N"),
                          put("dining_table_4", 1700, 6700, "S")] + furn,
          lab + [("BẾP", (3300, 7300))])
w = Walls()
ops1, f1, r2 = reading_front(w, 2650, 5350)
(w.add("WCF", (100, 9000), (3750, 9000)).op("WCF", 2900, 3600, "DW", DOOR)
 .add("WCR", (3750, 9000), (3750, 10500))
 .add("PN3F", (100, 10500), (4900, 10500)).op("PN3F", 3900, 4700, "DP", DOOR))
L1 = floor(w, ops1 + [back(1000, 3800, "SP", WINDOW)],
           [("P. ĐỌC SÁCH", (1500, 2350)), ("SINH HOẠT", (300, 8700))] + r2
           + [("WC", (1300, 9600)), ("PHÒNG NGỦ 3", (1300, 11900))],
           f1 + wc_fix(200, 3700, 10450, shower="W") + bed_e(12900)
           + [put("wardrobe", 200, 13400, "W"), put("wardrobe", 200, 12200, "W"), put("armchair", 300, 7000, "W")],
           [("H.LANG", (3850, 10100))], outlines=S["rails"])
option("PA8", "THANG L BẬC XOAY GÓC, BẾP LỌT DƯỚI VẾ DỌC", S,
       "Trệt: khách 5,2 m | vế ngang 10 bậc, 3 bậc xoay ở góc phải, vế dọc 7 bậc ra sau; quầy bếp nằm dưới vế dọc "
       "(trần > 2,1 m) | ăn | WC | PN1 15 m² cửa sổ, cửa thoát hiểm. Lầu 1: phòng đọc + ban công | PN2 | sinh hoạt | "
       "WC | PN3 19 m².",
       ["Ngắn hơn PA4 0,5 m nhờ bậc xoay; gầm vế dọc dùng làm bếp, không phí chỗ",
        "PN1 trệt 3,5 x 4,3 m, PN3 lầu 1 4,6 x 4,2 m đều có cửa sổ", "WC 2 tầng chồng phần lớn lên nhau",
        "Góc sinh hoạt lầu 1 sáng nhờ kính mái trên thang"],
       ["Bậc xoay ở góc hẹp phía trong", "Bếp mở hẳn ra khách, cần hút mùi mạnh",
        "PN2 nhỏ (9,1 m²), không cửa sổ trực tiếp"],
       T, L1)

# ---- PA9: U2 gần mặt tiền, khách gọn, WC dưới thang
S = U2(3600)
w = (Walls().add("SP", (1250, 4650), (4900, 4650))
     .add("WL", (1250, 4650), (1250, 6250)).op("WL", 4800, 5500, "DW", DOOR)
     .add("WB", (1250, 6250), (3000, 6250)).add("WR", (3000, 4650), (3000, 6250))
     .add("KB", (3000, 5750), (4900, 5750)).op("KB", 3300, 3900, "DK", DOOR))
ops, rooms, furn, lab = bz_pn(w, 10550, 0)
T = floor(w, [front(500, 4500, "C1", SHOPFRONT)] + ops,
          [("KHÁCH + ĂN + BẾP", (2300, 3300)), ("WC", (1450, 6050)), ("KHO", (3200, 5500))] + rooms,
          living(1700) + [put("shower_tray", 2050, 5300, "N"), put("wc", 1550, 5500, "N"),
                          put("wall_basin", 2350, 4700, "S")]
          + kitchen_e(5800) + [put("dining_table_4", 1800, 7300, "S"), put("kitchen_counter", 1300, 9900, "N")]
          + furn,
          lab + [("BẾP + ĂN", (1600, 9700))])
w = Walls()
ops1, f1 = reading_big(w, 3550)
w.add("STB", (1250, 5750), (4900, 5750)).op("STB", 1500, 4600, "K1", HIGH_WINDOW)
w.add("PN2L", (1250, 5750), (1250, 9450)).op("PN2L", 5900, 6700, "D2", DOOR)
ops, rooms, furn, lab = bz_window(w, 9450, 1)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 3250)), ("SẢNH + THANG", (250, 7500)),
                           ("PHÒNG NGỦ 2", (1450, 7900))] + rooms,
           f1 + bed_e(7600) + [put("wardrobe", 1300, 8050, "W")] + furn, lab)
option("PA9", "THANG U NGANG GẦN MẶT TIỀN, PHÍA SAU RỘNG", S,
       "Trệt: khách gọn 3,4 m | thang U ngang, WC dưới vế 2 + kho dưới chiếu nghỉ | bếp + ăn 4,8 m | PN1 14,7 m² "
       "cửa sổ sau, hành lang ra cửa thoát hiểm. Lầu 1: phòng đọc 15 m² + ban công | sảnh | PN2 12,6 m² | WC | PN3.",
       ["Phòng ngủ lớn nhất: PN1 14,7 m², PN2 12,6 m², PN3 13,3 m²", "Bếp + ăn rộng, có chỗ cho đảo bếp",
        "Phòng đọc 15 m² vuông vắn ra ban công", "PN1, PN3 có cửa sổ mặt hậu"],
       ["Phòng khách nhỏ nhất (3,4 x 4,6 m)", "WC trệt mở ra lối đi ngay cạnh phòng khách",
        "WC trệt (dưới thang) và WC lầu 1 không chồng nhau", "PN2 không cửa sổ trực tiếp"],
       T, L1)

# ---- PA10: bếp trước, khách giữa, U2 sau khách
S = U2(7200)
w = Walls()
k = kho_u2(w, 7200)
ops, rooms, furn, lab = bz_san(w, 9350, 0)
T = floor(w, [front(400, 1500, "C1", GLASS_DOOR), front(1900, 4400, "S1", WINDOW)] + ops,
          [("BẾP + ĂN + KHÁCH", (300, 3600))] + k + rooms,
          [put("kitchen_counter", 2000, 200, "S"), put("fridge", 4150, 900, "E"),
           put("dining_table_4", 1700, 1700, "S")] + living(5200) + furn,
          lab + [("P. KHÁCH", (2600, 6900))])
w = Walls()
ops1, f1, r2 = reading_front(w, 3450, 7150)
ops, rooms, furn, lab = bz_san(w, 9350, 1, glass=True)
L1 = floor(w, ops1 + ops, [("P. ĐỌC SÁCH", (1500, 3150)), ("SẢNH + THANG", (250, 5500))] + r2 + rooms,
           f1 + furn, lab)
option("PA10", "BẾP + ĂN MẶT TIỀN, KHÁCH GIỮA NHÀ, THANG U SAU KHÁCH", S,
       "Trệt: bếp + ăn ở mặt tiền (bồn rửa nhìn ra sân) | phòng khách giữa nhà, thang U ngang ở cuối phòng khách "
       "| PN1 15 m² + WC + sân rửa chân, cửa thoát hiểm. Lầu 1: phòng đọc 15 m² + ban công | PN2 12,6 m² | thang | "
       "PN3 15 m² | WC.",
       ["Vừa nấu vừa trông trẻ chơi ngoài sân; mùi bếp thoát ra mặt tiền",
        "Phòng khách yên tĩnh, kín đáo, thang là phông nền", "PN1, PN2, PN3 đều lớn (12,6..15 m²)",
        "WC 2 tầng chồng đúng nhau"],
       ["Phòng khách giữa nhà tối, không nhìn ra sân", "Khách vào nhà đi qua khu bếp",
        "PN1, PN2, PN3 không có cửa sổ trực tiếp (ô kính cao)"],
       T, L1)


# ------------------------------------------------------------------ vẽ
async def deck(call, name, cols=()):
    """Ban công / sân thượng trước sâu BAL (PA7: 1,6 m), lan can 2 lớp; cols: trụ đỡ ở góc ngoài."""
    await checked(call, "entity_create_polyline", points=[[0, 0], [0, -BAL], [5000, -BAL], [5000, 0]], color=4)
    await checked(call, "entity_create_polyline", points=[[100, 0], [100, -BAL + 100], [4900, -BAL + 100], [4900, 0]],
                  color=4)
    for pts in cols:
        await checked(call, "entity_create_polyline", points=[list(p) for p in pts], closed=True)
    await checked(call, "entity_create_text", text=f"{name} sâu {m(BAL)} m", x=1300, y=-BAL / 2 - 80, height=150)


def stair_draw(S, level):
    walk = S["walk"]
    if level == 0:      # trệt: phần thang trên mặt cắt (vế sau, chiếu nghỉ) nét đứt
        out = {"outlines": S["polys"][:CUT], "hidden": S["polys"][CUT:]}
    else:
        out = {"outlines": S["polys"] + S["rails"], "hidden": []}
    out["lines"] = [walk, arrow(walk)]
    out["labels"] = ([("LÊN", S["up"])] if level == 0 else [("XUỐNG", S["down"])] if level == 2
                     else [("LÊN TUM", S["up"]), ("XUỐNG", S["down"])])
    return out


def notes(opt, areas):
    lines = [opt["title"], "", "THANG: " + opt["stair"]["desc"], "", opt["idea"], ""]
    for name, rs in areas:
        lines += [f"DIỆN TÍCH {name} (thông thủy):"] + [f"   {n}: {a}" for n, a in rs] + [""]
    lines += ["ƯU ĐIỂM:"] + [f"  + {p}" for p in opt["pros"]] + ["", "NHƯỢC ĐIỂM:"] + [f"  - {c}" for c in opt["cons"]]
    return lines


def compose(oid, opt, areas):
    """PA<n>.png: mặt bằng các tầng (cùng tỉ lệ) | thuyết minh."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont

    ims = []
    floors = [f for f in ("tret", "lau1", "tum") if f in opt]
    for f in floors:
        p = render_png(os.path.join(OUT_N, f"{oid}_{f}.dxf"), os.path.join(OUT_N, f"_{oid}_{f}.png"),
                       region=REGION, inches=(4.8, 15.7), dpi=160)
        im = Image.open(p).convert("RGB")
        os.remove(p)
        ims.append(im)
    x0 = min(ImageChops.invert(im).getbbox()[0] for im in ims) - 20
    x1 = max(ImageChops.invert(im).getbbox()[2] for im in ims) + 20
    ims = [im.crop((max(0, x0), 0, min(im.width, x1), im.height)) for im in ims]
    font, bold = ImageFont.truetype(FONT, 24), ImageFont.truetype(FONT_B, 30)
    text = [p for line in notes(opt, areas) for p in (textwrap.wrap(line, 76, subsequent_indent="     ") or [""])]
    nw, head = NW, 70
    pw = ims[0].width
    sheet = Image.new("RGB", (len(ims) * pw + nw, ims[0].height + head), "white")
    d = ImageDraw.Draw(sheet)
    for k, (im, f) in enumerate(zip(ims, floors)):
        name = {"tret": "TRỆT", "lau1": "LẦU 1", "tum": "TUM"}[f]
        sheet.paste(im, (k * pw, head))
        d.text((k * pw + pw // 2, head // 2 + 10), f"{oid} · {name}", fill="black", font=bold, anchor="mm")
    y = head + 40
    for k, line in enumerate(text):
        d.text((len(ims) * pw + 20, y), line, fill="black", font=bold if k == 0 else font)
        y += 33
    path = os.path.join(OUT_N, f"{oid}.png")
    sheet.save(path)
    return path


def overview(ids):
    """ngang_so_sanh.png: mỗi ô = Trệt + Lầu 1 của 1 phương án, 5 ô / hàng."""
    from PIL import Image, ImageDraw, ImageFont

    cells = []
    for oid in ids:
        im = Image.open(os.path.join(OUT_N, f"{oid}.png"))
        pw = (im.width - NW) // (3 if "tum" in OPTIONS[oid] else 2)
        cells.append(im.crop((0, 0, 2 * pw, im.height)).resize((pw, im.height // 2)))
    cw, ch, head = max(c.width for c in cells), max(c.height for c in cells), 100
    cols = 5
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (cw * cols, (ch + head) * rows), "white")
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT_B, 24)
    for k, (oid, c) in enumerate(zip(ids, cells)):
        x, y = (k % cols) * cw, (k // cols) * (ch + head)
        sheet.paste(c, (x, y + head))
        for j, part in enumerate(textwrap.wrap(OPTIONS[oid]["title"], 44)[:2]):
            d.text((x + cw // 2, y + 30 + 34 * j), part, fill="black", font=font, anchor="mm")
    path = os.path.join(OUT_N, "ngang_so_sanh.png")
    sheet.save(path)
    print("so sánh:", path)


async def main(ids):
    os.makedirs(OUT_N, exist_ok=True)
    async with session() as (client, call):
        for oid in ids:
            opt = OPTIONS[oid]
            areas = []
            sites = opt.get("sites", {})
            floors = [(0, "tret", yard, "TRỆT"), (1, "lau1", sites.get("lau1", balcony), "LẦU 1")]
            if "tum" in opt:
                floors.append((2, "tum", sites["tum"], "TUM"))
            for level, f, site, name in floors:
                fl = opt[f]
                st = stair_draw(opt["stair"], level)
                spec = {**fl, "title": f"{opt['title']} · {name}", "idea": opt["idea"], "pros": opt["pros"],
                        "cons": opt["cons"], "stairs": [], "outlines": st["outlines"] + fl["outlines"],
                        "hidden": st["hidden"], "lines": st["lines"], "labels": st["labels"] + fl["labels"]}
                plan = await draw(call, spec, intent=f"Ngang {oid} {f}", level=level, stair={}, site=site,
                                  area_note="DIỆN TÍCH (thông thủy; phòng không vách tính cả thang + lối đi):")
                dxf = os.path.join(OUT_N, f"{oid}_{f}.dxf")
                await checked(call, "drawing_save_as", path=dxf)
                render_png(dxf, os.path.join(OUT_N, f"{oid}_{f}.png"), inches=(10.5, 15))
                rs = [(r["room"]["name"], r["room"].get("area_text", "")) for r in plan["rooms"]]
                areas.append((name, rs))
                print(oid, f, rs, "omitted:", plan.get("omitted"), flush=True)
            print("  ->", compose(oid, opt, areas), flush=True)
    if len(ids) > 1:
        overview(ids)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(OPTIONS)))
