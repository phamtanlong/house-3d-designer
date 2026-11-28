"""Sinh các phương án mặt bằng Lầu 1 (nhà 5 x 15 m) bằng AutoCAD MCP (engine ezdxf).

Mỗi phương án -> cad/out/<id>.dxf (mở bằng AutoCAD) + cad/out/<id>.png (ảnh xem nhanh).
Toạ độ mm: gốc (0,0) là góc trái mặt tiền, x theo bề ngang (0 → 5000), y vào sâu (0 → 15000);
y < 0 là ban công / phía đường. Lầu 1 → lầu 2 cao 3400.

Chạy:  ~/.local/pipx/venvs/autocad-mcp-pro/bin/python cad/floor1_options.py [PA1 PA2 ...]
"""
import asyncio
import os
import sys

from mcp_call import session
from plan_common import (DOOR, GLASS, GLASS_DOOR, HIGH_WINDOW, OUT, WINDOW, Walls, back, checked, contact_sheet,
                         draw, front, render_png)

# 20 bậc x 170 = 3400, mặt bậc 260; thang U = 2 vế x 10 bậc
STAIR = {"width": 1100, "risers": 20, "riser_height": 170, "going": 260, "kind": "u"}


def bedroom(y_bed_top, wardrobe_y, nightstand_low=True):
    """Giường đôi đầu sát tường trái, 2 tủ đầu giường, tủ áo sát tường phải."""
    items = [("double_bed", 200, y_bed_top, -90), ("nightstand", 200, y_bed_top + 500, -90)]
    if nightstand_low:
        items.append(("nightstand", 200, y_bed_top - 1600, -90))
    return items + [("wardrobe", 4800, wardrobe_y, 90)]


OPTIONS = {}

# ------------------------------------------------------------------ PA1
w = (Walls()
     .add("HALL", (100, 4000), (4900, 4000)).op("HALL", 3900, 4700, "D1", DOOR)
     .add("ST_WC", (2550, 5000), (2550, 8400))
     .add("WC_F", (2550, 5000), (3850, 5000))
     .add("COR", (3850, 5000), (3850, 11400)).op("COR", 7350, 8100, "D2", DOOR).op("COR", 8600, 9400, "D3", DOOR)
     .add("MID", (100, 8400), (3850, 8400)).op("MID", 200, 1150, "K1", GLASS)
     .add("WELL", (1200, 8400), (1200, 11400)).op("WELL", 8500, 11300, "K2", GLASS)
     .add("BACK", (100, 11400), (4900, 11400)).op("BACK", 3900, 4700, "D4", DOOR))
OPTIONS["PA1"] = {
    "title": "PA1 - GIỐNG MÔ HÌNH 3D",
    "idea": "PN trước + ban công | thang U & WC giữa nhà | phòng đọc cạnh giếng trời | PN sau",
    "pros": ["2 PN đều có cửa ra mặt tiền / mặt hậu", "Phòng đọc yên tĩnh, nhìn ra giếng trời",
             "WC chồng thẳng các tầng (gom ống)"],
    "cons": ["WC hẹp 1,2 m", "Hành lang dài ~6 m"],
    "walls": w.walls,
    "openings": w.openings + [front(700, 4300, "C1", GLASS_DOOR), back(1400, 3600, "S1", WINDOW)],
    "stairs": [((750, 5000), 90, "right")],
    "rooms": [("PHÒNG NGỦ 2", (1300, 3700)), ("SẢNH", (2600, 4800)), ("WC", (2700, 7900)),
              ("G.TRỜI", (250, 9300)), ("P. ĐỌC SÁCH", (1400, 11150)), ("PHÒNG NGỦ 3", (1300, 14600))],
    "voids": [(200, 8450, 1150, 11350)],
    "furniture": bedroom(2900, 1000) + bedroom(13900, 12500) + [
        ("shower_tray", 2650, 5100, 0), ("wc", 2600, 6900, -90), ("wall_basin", 2600, 8300, -90),
        ("desk", 1250, 10600, -90), ("armchair", 3800, 9600, 90),
        ("bookshelf", 2100, 11350, 180), ("bookshelf", 2900, 11350, 180), ("bookshelf", 3750, 11350, 180)],
}

# ------------------------------------------------------------------ PA2
w = (Walls()
     .add("READ", (100, 3000), (4900, 3000)).op("READ", 3900, 4700, "D1", DOOR)
     .add("ST_WC", (2550, 4000), (2550, 7500))
     .add("WC_F", (2550, 4000), (3850, 4000))
     .add("COR", (3850, 4000), (3850, 12000)).op("COR", 6500, 7250, "D2", DOOR).op("COR", 7700, 8500, "D3", DOOR)
     .op("COR", 10900, 11900, "K3", GLASS)
     .add("MID", (100, 7500), (3850, 7500))
     .add("PN2_B", (100, 10800), (3850, 10800)).op("PN2_B", 600, 3300, "K1", WINDOW)
     .add("BACK", (100, 12000), (4900, 12000)).op("BACK", 600, 3300, "K2", WINDOW).op("BACK", 3900, 4700, "D4", DOOR))
OPTIONS["PA2"] = {
    "title": "PA2 - PHÒNG ĐỌC Ở MẶT TIỀN",
    "idea": "Phòng đọc / sinh hoạt chung + ban công phía trước | thang U & WC | PN2 giữa nhà | giếng trời | PN3 sau",
    "pros": ["2 PN lùi sâu, tránh ồn và bụi mặt đường", "Phòng đọc rộng, sáng, có ban công",
             "Giếng trời ngang nhà chiếu sáng cả PN2 và PN3"],
    "cons": ["PN2 chỉ lấy sáng qua giếng trời", "2 PN nhỏ hơn PA1", "Hành lang dài ~8 m"],
    "walls": w.walls,
    "openings": w.openings + [front(700, 4300, "C1", GLASS_DOOR), back(1400, 3600, "S1", WINDOW)],
    "stairs": [((750, 4000), 90, "right")],
    "rooms": [("P. ĐỌC SÁCH", (1100, 1350)), ("SẢNH", (2600, 3800)), ("WC", (2700, 6100)),
              ("PHÒNG NGỦ 2", (900, 10600)), ("GIẾNG TRỜI", (1200, 11850)), ("PHÒNG NGỦ 3", (1300, 14600))],
    "voids": [(200, 10850, 3800, 11950)],
    "furniture": [("bookshelf", 1800, 2950, 180), ("bookshelf", 2600, 2950, 180), ("bookshelf", 3400, 2950, 180),
                  ("desk", 200, 2500, -90), ("armchair", 4800, 900, 90),
                  ("shower_tray", 2650, 4100, 0), ("wc", 2600, 5900, -90), ("wall_basin", 2600, 7300, -90),
                  ("double_bed", 200, 9900, -90), ("nightstand", 200, 10400, -90), ("nightstand", 200, 8300, -90),
                  ("wardrobe", 3800, 9200, 90)] + bedroom(14200, 12900),
}

# ------------------------------------------------------------------ PA3
w = (Walls()
     .add("HALL", (100, 4000), (4900, 4000)).op("HALL", 3900, 4700, "D1", DOOR)
     .add("ST_B", (100, 6300), (3650, 6300))
     .add("COR", (3650, 6300), (3650, 11400)).op("COR", 6450, 7200, "D2", DOOR).op("COR", 8800, 9600, "D3", DOOR)
     .add("WC_L", (1600, 6300), (1600, 8650)).op("WC_L", 6800, 8200, "K3", HIGH_WINDOW)
     .add("MID", (100, 8650), (3650, 8650)).op("MID", 200, 1550, "K1", GLASS)
     .add("BACK", (100, 11400), (4900, 11400)).op("BACK", 3900, 4700, "D4", DOOR))
OPTIONS["PA3"] = {
    "title": "PA3 - THANG U XOAY NGANG",
    "idea": "PN trước + ban công | thang U chạy ngang nhà (sâu 2,2 m) | WC vuông + giếng trời | phòng đọc | PN sau",
    "pros": ["Thang chỉ chiếm 2,2 m chiều sâu", "WC vuông 2,0 x 2,25 m, dễ bố trí",
             "Phòng đọc rộng hơn, nhìn ra giếng trời"],
    "cons": ["Phải đổi thang ở mọi tầng (khác mô hình 3D)", "Chiếu nghỉ sát tường bên, tối hơn"],
    "walls": w.walls,
    "openings": w.openings + [front(700, 4300, "C1", GLASS_DOOR), back(1400, 3600, "S1", WINDOW)],
    "stairs": [((3640, 4600), 180, "right")],
    "rooms": [("PHÒNG NGỦ 2", (1300, 3700)), ("SẢNH", (3750, 5600)), ("WC", (1700, 7800)),
              ("G.TRỜI", (250, 7300)), ("P. ĐỌC SÁCH", (300, 11150)), ("PHÒNG NGỦ 3", (1300, 14600))],
    "voids": [(200, 6350, 1550, 8600)],
    "furniture": bedroom(2900, 1000) + bedroom(13900, 12500) + [
        ("shower_tray", 1700, 6400, 0), ("wc", 3100, 8600, 180), ("wall_basin", 2450, 8600, 180),
        ("desk", 300, 8700, 0), ("armchair", 3600, 10000, 90),
        ("bookshelf", 2200, 11350, 180), ("bookshelf", 3000, 11350, 180)],
}

# ------------------------------------------------------------------ PA4
w = (Walls()
     .add("HALL", (100, 4000), (4900, 4000)).op("HALL", 3900, 4700, "D1", DOOR)
     .add("ST_R", (2550, 5000), (2550, 8450)).op("ST_R", 5100, 8350, "K1", GLASS)
     .add("WELL_F", (2550, 5000), (3850, 5000)).op("WELL_F", 2650, 3750, "K2", GLASS)
     .add("COR", (3850, 5000), (3850, 11000)).op("COR", 5100, 8350, "K3", GLASS).op("COR", 9900, 10700, "D2", DOOR)
     .add("MID", (100, 8450), (3850, 8450)).op("MID", 2650, 3750, "K4", GLASS)
     .add("BACK", (100, 11000), (3850, 11000))
     .add("PN3_R", (3350, 11000), (3350, 14900)).op("PN3_R", 11150, 11950, "D3", DOOR)
     .add("WC_F", (3350, 12000), (4900, 12000)).op("WC_F", 3700, 4400, "D4", DOOR))
OPTIONS["PA4"] = {
    "title": "PA4 - GIẾNG TRỜI LỚN GIỮA NHÀ, WC Ở MẶT HẬU",
    "idea": "PN trước + ban công | thang U + giếng trời 1,2 x 3,4 m | phòng đọc nhìn giếng trời | PN sau + WC mặt hậu",
    "pros": ["Giếng trời giữa thang - hành lang - phòng đọc: sáng & thoáng nhất", "WC có cửa sổ mặt hậu, thông gió tự nhiên",
             "Phòng đọc rộng ~9 m²"],
    "cons": ["PN3 nhỏ (3,1 m ngang)", "WC không chồng thẳng WC trệt hiện tại"],
    "walls": w.walls,
    "openings": w.openings + [front(700, 4300, "C1", GLASS_DOOR), back(700, 2900, "S1", WINDOW),
                              back(3700, 4500, "S2", HIGH_WINDOW)],
    "stairs": [((750, 5000), 90, "right")],
    "rooms": [("PHÒNG NGỦ 2", (1300, 3700)), ("SẢNH", (2600, 4800)), ("G.TRỜI", (2650, 7000)),
              ("P. ĐỌC SÁCH", (600, 9700)), ("PHÒNG NGỦ 3", (300, 14600)), ("WC", (3500, 14600))],
    "voids": [(2600, 5050, 3800, 8400)],
    "furniture": bedroom(2900, 1000) + [
        ("desk", 2400, 8500, 0), ("bookshelf", 200, 10900, -90), ("bookshelf", 200, 10100, -90),
        ("armchair", 2300, 10950, 180),
        ("double_bed", 200, 13900, -90), ("nightstand", 200, 14400, -90), ("nightstand", 200, 12300, -90),
        ("wardrobe", 200, 11050, 0),
        ("shower_tray", 4800, 14800, 180), ("wc", 4800, 12950, 90), ("wall_basin", 3400, 13500, -90)],
}

# ------------------------------------------------------------------ PA5
w = (Walls()
     .add("HALL", (100, 4000), (4900, 4000)).op("HALL", 3900, 4700, "D1", DOOR)
     .add("ST_WC", (2550, 5000), (2550, 8400))
     .add("WC_F", (2550, 5000), (3850, 5000))
     .add("COR", (3850, 5000), (3850, 8400)).op("COR", 7350, 8100, "D2", DOOR)
     .add("ARCH", (3850, 8400), (4900, 8400)).op("ARCH", 3900, 4800, "L1", {"kind": "window", "sill": 0, "height": 2400})
     .add("MID", (100, 8400), (3850, 8400)).op("MID", 200, 1150, "K1", GLASS)
     .add("WELL", (1200, 8400), (1200, 11000)).op("WELL", 8500, 10900, "K2", GLASS)
     .add("BACK", (100, 11000), (4900, 11000)).op("BACK", 3900, 4700, "D3", DOOR)
     .add("LOGGIA", (100, 13600), (4900, 13600)).op("LOGGIA", 700, 4300, "C2", GLASS_DOOR))
OPTIONS["PA5"] = {
    "title": "PA5 - THƯ VIỆN MỞ + LÔ GIA SAU",
    "idea": "PN trước + ban công | thang U & WC | phòng đọc mở (không vách) dọc hành lang + giếng trời | PN sau có lô gia",
    "pros": ["Phòng đọc mở, thoáng, liền mạch với giếng trời", "PN3 có lô gia sau: cây xanh, thông gió, che nắng",
             "Lõi thang - WC giữ như PA1"],
    "cons": ["Phòng đọc không kín, kém riêng tư (nét kính giữa hành lang và phòng đọc = ô mở 0,9 m, không cánh)",
             "PN3 nhỏ hơn PA1 (sâu 2,55 m)"],
    "walls": w.walls,
    "openings": w.openings + [front(700, 4300, "C1", GLASS_DOOR), back(300, 4700, "LC", {"kind": "window", "sill": 1100, "height": 1500})],
    "stairs": [((750, 5000), 90, "right")],
    "rooms": [("PHÒNG NGỦ 2", (1300, 3700)), ("SẢNH", (2600, 4800)), ("WC", (2700, 7900)), ("G.TRỜI", (250, 9300)),
              ("P. ĐỌC SÁCH (MỞ)", (1300, 10850)), ("PHÒNG NGỦ 3", (2300, 12100)),
              ("LÔ GIA", (1900, 14500))],
    "voids": [(200, 8450, 1150, 10950)],
    "furniture": bedroom(2900, 1000) + [
        ("shower_tray", 2650, 5100, 0), ("wc", 2600, 6900, -90), ("wall_basin", 2600, 8300, -90),
        ("desk", 1250, 10400, -90), ("armchair", 2400, 8500, 0),
        ("bookshelf", 2100, 11000, 180), ("bookshelf", 2900, 11000, 180),
        ("double_bed", 200, 13000, -90), ("nightstand", 200, 13500, -90), ("wardrobe", 4800, 12000, 90)],
}

# ------------------------------------------------------------------ PA6
# Theo quy tắc bố trí + lưới của bản 3D: thang 3 vế sát tường phải (x 3020..4800, y 5650..10250), hành lang
# x 2020..3020 cạnh thang; khối sau như backBedroom() (PN3 + hành lang trái 1 m + WC ngang sát mặt hậu).
X_ST, X_LF, X_R, Y_ST0, Y_ST1, G = 3020, 3800, 4800, 5650, 10250, 260


def winder_stair():
    """Thang như `stairs()` trong index.html: 4 bậc ngang → bậc chéo góc → 11 bậc dọc → bậc chéo → 4 bậc ngang
    (21 bậc, mặt bậc 260, vế 1000). arch_stair không vẽ được bậc chéo nên vẽ tay: mặt bậc (đa giác kín),
    lan can phía phòng đọc, đường đi + mũi tên. Trả về (outlines, lines, labels)."""
    yb, yc = Y_ST0 + 1000, Y_ST1 - 1000

    def rect(x0, x1, y0, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    treads = [rect(X_ST + k * G, X_ST + (k + 1) * G, Y_ST0, yb) for k in range(3)]
    treads += [[(X_LF, Y_ST0), (X_R, Y_ST0), (X_LF, yb)], [(X_R, Y_ST0), (X_R, yb), (X_LF, yb)]]
    treads += [rect(X_LF, X_R, yb + k * G, yb + (k + 1) * G) for k in range(10)]
    treads += [[(X_LF, yc), (X_R, yc), (X_R, Y_ST1)], [(X_LF, yc), (X_R, Y_ST1), (X_LF, Y_ST1)]]
    treads += [rect(X_LF - (k + 1) * G, X_LF - k * G, yc, Y_ST1) for k in range(3)]
    rails = [rect(X_ST, X_ST + 40, yb, yc), rect(X_ST, X_R, Y_ST0 - 40, Y_ST0)]
    ym0, ym1, xm = (Y_ST0 + yb) / 2, (yc + Y_ST1) / 2, (X_LF + X_R) / 2
    walk = [[(X_ST + 80, ym0), (xm, ym0), (xm, ym1), (X_ST + 130, ym1)],
            [(X_ST + 310, ym1 - 100), (X_ST + 130, ym1), (X_ST + 310, ym1 + 100)]]
    return treads + rails, walk, [("LÊN", (X_ST + 60, ym0 + 120)), ("XUỐNG", (X_ST + 40, yc + 110))]


S_OUT, S_LINES, S_LABELS = winder_stair()
w = (Walls()
     .add("PN2", (100, 3450), (4900, 3450)).op("PN2", 1000, 1950, "K1", HIGH_WINDOW).op("PN2", 2120, 2920, "D1", DOOR)
     .op("PN2", 3200, 4600, "K2", HIGH_WINDOW)
     .add("ST_BK", (1250, 10300), (4900, 10300)).op("ST_BK", 1600, 2800, "K3", HIGH_WINDOW)
     .op("ST_BK", 3200, 4600, "K4", HIGH_WINDOW)
     .add("PN3_L", (1250, 10300), (1250, 13750)).op("PN3_L", 10500, 11250, "D2", DOOR)
     .add("PN3_B", (1250, 13750), (4900, 13750)).op("PN3_B", 1450, 2100, "K5", HIGH_WINDOW)
     .add("WC_L", (2250, 13750), (2250, 14900)).op("WC_L", 13850, 14550, "D3", DOOR))
OPTIONS["PA6"] = {
    "title": "PA6 - PHÒNG ĐỌC BAO QUANH CẦU THANG",
    "idea": "PN2 ra mặt tiền + ban công | phòng đọc chữ L ôm mặt trước + bên trái cầu thang, mở thẳng ra lỗ thang "
            "(giếng trời kính trên mái) | PN3 + WC ngang phía sau như 3D",
    "area_note": "DIỆN TÍCH (thông thủy; P. ĐỌC SÁCH gồm cả thang + hành lang 1 m + hành lang sau):",
    "pros": ["Khu đọc ~16 m² (dải trước thang 4,6 x 2,1 + dải trái 1,8 x 3,6; chưa kể lối đi 1 m cạnh thang), "
             "gấp ~2 lần phòng đọc 8,7 m² hiện tại",
             "Ánh sáng giếng trời trên lỗ thang rọi thẳng xuống khu đọc suốt ngày, dịu, không chói nắng / ồn từ đường",
             "PN2 có cửa sổ + cửa kính ra ban công (bản 3D hiện tại PN2 không có cửa sổ), ô kính cao chia sáng "
             "cho phòng đọc",
             "Thang, WC, PN3 giữ nguyên lưới 3D: không ảnh hưởng trệt / tum"],
    "cons": ["Phòng đọc là không gian mở, lối lên tum / xuống trệt đi ngang qua; tiếng ồn trệt vọng lên lỗ thang",
             "Không có cửa sổ trực tiếp: góc trước bên trái tối hơn sát lỗ thang; tối / mưa phải bật đèn",
             "Ban công thuộc PN2, phòng đọc mất view ra đường",
             "Cần lan can 2 phía lỗ thang (mặt trước vế đầu + mép giếng thang)"],
    "walls": w.walls,
    "openings": w.openings + [front(900, 2400, "C1", GLASS_DOOR), front(3000, 4500, "C2", WINDOW),
                              back(400, 1200, "S1", WINDOW), back(1350, 2050, "S2", WINDOW),
                              back(3250, 3850, "S3", HIGH_WINDOW)],
    "stairs": [],
    "outlines": S_OUT,
    "lines": S_LINES,
    "rooms": [("PHÒNG NGỦ 2", (1000, 1400)), ("P. ĐỌC SÁCH", (2100, 5300)), ("PHÒNG NGỦ 3", (1950, 13400)),
              ("WC", (2330, 14150))],
    "labels": S_LABELS + [("HÀNH LANG", (300, 14250))],
    "voids": [(X_ST + 40, Y_ST0 + 1000, X_LF, Y_ST1 - 1000)],
    "furniture": [
        ("double_bed", 4800, 1000, 90), ("nightstand", 4800, 500, 90), ("nightstand", 4800, 2600, 90),
        ("wardrobe", 200, 3350, -90),
        ("dining_table_4", 350, 3700, 0), ("desk", 3300, 3500, 0), ("chair", 4250, 4650, 180),
        ("bookshelf", 200, 6500, -90), ("bookshelf", 200, 7300, -90), ("bookshelf", 200, 8100, -90),
        ("bookshelf", 200, 8900, -90),
        ("armchair", 700, 6000, 0), ("coffee_table", 600, 7050, 0), ("armchair", 1600, 8700, 180),
        ("double_bed", 4800, 11250, 90), ("nightstand", 4800, 10750, 90), ("nightstand", 4800, 12850, 90),
        ("wardrobe", 1300, 12500, -90), ("wardrobe", 1300, 13700, -90),
        ("wall_basin", 2950, 14800, 180), ("shower_tray", 3950, 14800, 180), ("wc", 4800, 14080, 90)],
}


# ------------------------------------------------------------------ vẽ
async def balcony(call):
    """Ban công trước 1,2 m: lan can 2 lớp."""
    await checked(call, "entity_create_polyline", points=[[0, 0], [0, -1200], [5000, -1200], [5000, 0]], color=4)
    await checked(call, "entity_create_polyline", points=[[100, 0], [100, -1100], [4900, -1100], [4900, 0]], color=4)
    await checked(call, "entity_create_text", text="BAN CÔNG  5,8 m²", x=1700, y=-750, height=150)


async def main(ids):
    os.makedirs(OUT, exist_ok=True)
    async with session() as (client, call):
        for oid in ids:
            plan = await draw(call, OPTIONS[oid], intent=f"Lau 1 - {oid}", level=1, stair=STAIR, site=balcony,
                              area_note=OPTIONS[oid].get("area_note", "DIỆN TÍCH (thông thủy; SẢNH gồm cả thang + "
                                                         "hành lang; G.TRỜI = giếng trời):"))
            dxf = os.path.join(OUT, f"{oid}.dxf")
            await checked(call, "drawing_save_as", path=dxf)
            png = render_png(dxf, os.path.join(OUT, f"{oid}.png"))
            rooms = {r["room"]["name"]: r["room"].get("area_text") for r in plan["rooms"]}
            print(oid, png, rooms, "omitted:", plan.get("omitted"), "critique:", plan.get("critique"), flush=True)
    if len(ids) > 1:
        contact_sheet(ids, OUT, os.path.join(OUT, "lau1_so_sanh.png"), region=(-1300, -1500, 5600, 16800),
                      inches=(5.2, 13))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(OPTIONS)))
