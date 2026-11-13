"""Sinh các phương án mặt bằng TẦNG TRỆT (nhà 5 x 15 m + sân trước 5 m) bằng AutoCAD MCP (engine ezdxf).

Trệt: phòng khách, bếp (+ ăn), 1 phòng ngủ (PN1), 1 WC. Sân trước 5 m: đỗ ô tô + chỗ chơi cho trẻ.
Quy tắc của chủ nhà (áp cho mọi phương án):
  - Cầu thang chạy dọc chiều dài nhà, sát tường bên phải.
  - Hành lang chạy từ trước ra sau, rộng bằng bề rộng thang: dải phải x 3800..4800 (thông thủy 1000)
    vừa là thang vừa là hành lang; vách hành lang trục x = 3750; các phòng ở dải trái x 200..3700 (3,5 m).
  - WC quay ngang: cạnh dài theo bề ngang nhà (x), cạnh ngắn theo chiều sâu (y).
Thang nằm trong dải hành lang nên chặn lối đi: đầu thang quay vào trong nhà phải giáp một phòng chung
mở (khách / ăn) dài thêm >= 900 qua mút thang để vòng từ dải trái sang hành lang.
Mỗi phương án -> cad/out/tret/<id>.dxf + <id>.png; tất cả -> cad/out/tret/tret_so_sanh.png.
Toạ độ như cad/plan_common.py; y < 0 là sân trước (cổng ở y = -5000). Trệt cao 3600.

Chạy:  ~/.local/pipx/venvs/autocad-mcp-pro/bin/python cad/tret_options.py [PA1 PA2 ...]
"""
import asyncio
import os
import sys

from mcp_call import session
from plan_common import (DOOR, GLASS, GLASS_DOOR, HIGH_WINDOW, OUT, WINDOW, Walls, back, checked, contact_sheet,
                         draw, front, render_png)

OUT_T = os.path.join(OUT, "tret")
# 20 bậc x 180 = 3600, mặt bậc 260 (2R + G = 620), vế rộng 1000 = bề rộng hành lang
STAIR = {"width": 1000, "risers": 20, "riser_height": 180, "going": 260, "kind": "straight"}
SHOPFRONT = {"kind": "window", "sill": 0, "height": 3000}      # cửa kính lùa / xếp mặt tiền trệt
FLIGHT = {"kind": "straight", "risers": 10}                      # 1 vế của thang 2 vế nối tiếp
LANDING = 1000


def stair2(y0):
    """Thang thẳng 2 vế nối tiếp sát tường phải, lên về phía sau: 10 bậc + chiếu nghỉ 1,0 m + 10 bậc.

    Chiếm dải x 3800..4800, y y0..y0 + 5680."""
    y1 = y0 + 9 * 260
    return {"stairs": [((4300, y0), 90, "left", FLIGHT), ((4300, y1 + LANDING), 90, "left", FLIGHT)],
            "outlines": [[(3800, y1), (4800, y1), (4800, y1 + LANDING), (3800, y1 + LANDING)]],
            "labels": [("CHIẾU", (3950, y1 + 650)), ("NGHỈ", (3950, y1 + 400))]}


def living(y0, y1, tv_x=3650):
    """Sofa 3 chỗ sát tường trái, bàn trà, kệ TV ở x = tv_x (quay sang trái); căn giữa đoạn y0..y1."""
    c = (y0 + y1) // 2
    return [("sofa_3_seat", 200, c + 1100, -90), ("coffee_table", 1500, c + 550, -90),
            ("bookshelf", tv_x, c - 400, 90)]


def kitchen(y_top):
    """Bếp chữ I sát tường trái, kết thúc ở y_top; tủ lạnh ngay trước bếp."""
    return [("kitchen_counter", 200, y_top, -90), ("fridge", 200, y_top - 2450, -90)]


def wc_row(y_wall):
    """WC ngang 3,5 x 1,4 m (x 200..3700): tắm đứng - bồn cầu - lavabo dọc tường y_wall (phía trước WC);
    cửa ở đầu phải, mở ra hành lang."""
    return [("shower_tray", 300, y_wall, 0), ("wc", 1500, y_wall, 0), ("wall_basin", 2200, y_wall, 0)]


def bedroom(c, wardrobe_y):
    """Giường đôi đầu sát tường trái căn giữa y = c, 2 tab đầu giường; tủ áo sát tường phải từ wardrobe_y."""
    return [("double_bed", 200, c + 800, -90), ("nightstand", 200, c + 1300, -90), ("nightstand", 200, c - 800, -90),
            ("wardrobe", 4800, wardrobe_y, 90)]


def back_block(w, y_kitchen):
    """Sau bếp: giếng trời 3,5 x 1,2 | WC ngang 3,5 x 1,4 | PN1 hết bề ngang nhà (cửa ở cuối hành lang).

    Trả về (walls, y_pn1) với y_pn1 là trục vách trước PN1."""
    y_wc = y_kitchen + 1300                 # vách trước WC
    y_pn = y_wc + 1550                      # vách trước PN1
    (w.add("KB", (100, y_kitchen), (3750, y_kitchen)).op("KB", 300, 3600, "K1", GLASS)
     .add("WCF", (100, y_wc), (3750, y_wc)).op("WCF", 300, 3600, "K2", HIGH_WINDOW)
     .add("COR", (3750, y_kitchen), (3750, y_pn)).op("COR", y_kitchen + 100, y_wc - 100, "K3", GLASS)
     .op("COR", y_pn - 850, y_pn - 150, "D1", DOOR)
     .add("PNF", (100, y_pn), (4900, y_pn)).op("PNF", 3900, 4700, "D2", DOOR))
    return w, y_pn


def back_rooms(y_kitchen, y_pn):
    y_wc = y_kitchen + 1300
    rooms = [("G.TRỜI", (300, y_wc - 350)), ("WC", (2000, y_pn - 400))]
    return rooms, [(200, y_kitchen + 50, 3700, y_wc - 50)], wc_row(y_wc + 50)


OPTIONS = {}

# ------------------------------------------------------------------ PA1
S = stair2(300)
w, y_pn = back_block(Walls(), 8350)
rooms, voids, wc = back_rooms(8350, y_pn)
OPTIONS["PA1"] = {
    "title": "PA1 - THANG ĐẦU NHÀ, KHÁCH + ĂN + BẾP LIỀN, PN1 CUỐI NHÀ",
    "idea": "Thang 2 vế dọc tường phải ngay sau mặt tiền | khách - ăn - bếp liền mạch bên trái | giếng trời "
            "| WC ngang | PN1 hết bề ngang ở cuối hành lang",
    "pros": ["Hành lang 1,0 m thẳng từ chân thang ra sau, không lãng phí", "Khách nhìn thẳng ra sân trông trẻ",
             "Bếp, hành lang, WC đều sáng nhờ giếng trời 3,5 x 1,2 m", "PN1 rộng 4,6 m, yên tĩnh, cửa sổ mặt hậu",
             "Lên Lầu 1 tới giữa nhà (y 6,0 m): hành lang Lầu 1 đi tiếp ra sau"],
    "cons": ["Bếp mở ra khách: cần hút mùi mạnh", "WC lấy sáng gián tiếp (cửa sổ cao ra giếng trời)",
             "Mặt tiền trệt mất 1,0 m cho chân thang"],
    "walls": w.walls,
    "openings": w.openings + [front(500, 3400, "C1", SHOPFRONT), back(700, 3300, "S1", WINDOW)],
    "rooms": [("KHÁCH + ĂN + BẾP", (1200, 4700))] + rooms + [("PHÒNG NGỦ 1", (2400, 14600))],
    "voids": voids,
    "labels": S["labels"] + [("BẾP + ĂN", (1000, 8100)), ("H.LANG", (3850, 10300))],
    "furniture": living(200, 4600) + kitchen(8300) + [("dining_table_4", 1700, 5300, 0)] + wc
                 + bedroom(13000, 12200),
}
OPTIONS["PA1"].update(stairs=S["stairs"], outlines=S["outlines"])

# ------------------------------------------------------------------ PA2
S = stair2(300)
w = (Walls()
     .add("KB", (100, 8350), (3750, 8350)).op("KB", 300, 3600, "K1", GLASS)
     .add("COR", (3750, 8350), (3750, 9650)).op("COR", 8450, 9550, "K2", GLASS)
     .add("PNF", (100, 9650), (4900, 9650)).op("PNF", 300, 3600, "K3", GLASS).op("PNF", 3900, 4700, "D1", DOOR)
     .add("WCF", (100, 13300), (2750, 13300)).op("WCF", 1900, 2600, "D2", DOOR)
     .add("WCR", (2750, 13300), (2750, 14900)))
OPTIONS["PA2"] = {
    "title": "PA2 - PN1 KHÉP KÍN (WC NGANG TRONG PHÒNG) + KHO GẦM THANG",
    "idea": "Như PA1 phía trước | giếng trời | PN1 cuối nhà có WC ngang riêng ở mặt hậu, kho dưới vế thang 2",
    "pros": ["PN1 19,4 m² có WC riêng, có cửa sổ - tiện cho ông bà ban đêm", "PN1 nhìn ra giếng trời qua vách kính",
             "Gầm vế 2 (cao > 2,1 m từ y 4,3 m) làm kho đồ"],
    "cons": ["WC duy nhất của trệt nằm trong PN1: khách phải lên lầu", "Bếp mở ra khách: cần hút mùi mạnh"],
    "walls": w.walls,
    "openings": w.openings + [front(500, 3400, "C1", SHOPFRONT), back(500, 2500, "S1", HIGH_WINDOW),
                              back(3000, 4600, "S2", WINDOW)],
    "rooms": [("KHÁCH + ĂN + BẾP", (1200, 4700)), ("G.TRỜI", (300, 9300)), ("PHÒNG NGỦ 1", (2400, 12950)),
              ("WC", (1200, 14000))],
    "voids": [(200, 8400, 3700, 9600)],
    "labels": S["labels"] + [("BẾP + ĂN", (1000, 8100)), ("KHO", (3900, 5600))],
    "furniture": living(200, 4600) + kitchen(8300) + [("dining_table_4", 1700, 5300, 0)] + [
        ("double_bed", 200, 12600, -90), ("nightstand", 200, 13100, -90), ("nightstand", 200, 11000, -90),
        ("wardrobe", 4800, 10500, 90), ("desk", 4600, 14800, 180),
        ("shower_tray", 1100, 14800, 180), ("wc", 1680, 14800, 180), ("wall_basin", 2450, 14800, 180)],
}
OPTIONS["PA2"].update(stairs=S["stairs"], outlines=S["outlines"])

# ------------------------------------------------------------------ PA3
# Hiên trước 1,2 m dưới sàn lầu 1: tường bên chạy tới chỉ giới (y = 0), mặt tiền trệt lùi vào trục y = 1300.
EXT_PORCH = {"id": "EXT", "axis": [[100, 0], [100, 14900], [4900, 14900], [4900, 0]],
             "thickness": 200, "closed": False, "material": "brick"}
S = stair2(1500)
w, y_pn = back_block(Walls(), 9200)
rooms, voids, wc = back_rooms(9200, y_pn)
w.walls[0] = EXT_PORCH
w.walls.append({"id": "FACADE", "axis": [[100, 1300], [4900, 1300]], "thickness": 200, "material": "brick"})
OPTIONS["PA3"] = {
    "title": "PA3 - HIÊN TRƯỚC CÓ MÁI (NHƯ PA1, MẶT TIỀN LÙI 1,2 M)",
    "idea": "Hiên 1,2 m dưới sàn lầu 1 | thang 2 vế dọc tường phải | khách - ăn - bếp liền | giếng trời "
            "| WC ngang | PN1 hết bề ngang",
    "pros": ["Lối vào có mái che mưa nắng, chỗ thay giày, để xe đạp", "Kính mặt tiền được che nắng, khách mát hơn",
             "Ô tô đỗ thoải mái hơn (sân + hiên = 6,2 m)", "Hành lang thẳng, giếng trời sáng bếp + WC như PA1"],
    "cons": ["PN1 ngắn lại còn 2,7 m (4,6 x 2,7 m)", "Khách ngắn hơn PA1 1,2 m", "Bếp mở ra khách: cần hút mùi mạnh"],
    "walls": w.walls,
    "openings": w.openings + [{"id": "C1", "tag": "C1", "wall": "FACADE", "offset": 500, "width": 3000, **SHOPFRONT},
                              {"id": "S1", "tag": "S1", "wall": "EXT", "offset": 14900 + 600, "width": 2600,
                               **WINDOW}],
    "rooms": [("KHÁCH + ĂN + BẾP", (1200, 5500))] + rooms + [("PHÒNG NGỦ 1", (2400, 14600))],
    "voids": voids,
    "labels": S["labels"] + [("HIÊN (mái = sàn lầu 1)", (900, 650)), ("BẾP + ĂN", (1000, 8950)),
                             ("H.LANG", (3850, 11150))],
    "furniture": living(1400, 5600) + kitchen(9150) + [("dining_table_4", 1700, 5800, 0)] + wc
                 + bedroom(13450, 13000),
}
OPTIONS["PA3"].update(stairs=S["stairs"], outlines=S["outlines"])

# ------------------------------------------------------------------ PA4
S = stair2(9100)
w = (Walls()
     .add("COR", (3750, 100), (3750, 6750)).op("COR", 3000, 3800, "D1", DOOR).op("COR", 4650, 5350, "D2", DOOR)
     .op("COR", 5600, 6600, "K1", GLASS)
     .add("PNB", (100, 3950), (3750, 3950))
     .add("WCB", (100, 5450), (3750, 5450)).op("WCB", 300, 3600, "K2", HIGH_WINDOW)
     .add("SH", (100, 6750), (3750, 6750)).op("SH", 300, 3600, "K3", GLASS))
OPTIONS["PA4"] = {
    "title": "PA4 - THANG CUỐI NHÀ, PN1 MẶT TIỀN, SINH HOẠT CHUNG PHÍA SAU",
    "idea": "PN1 trước (cửa sổ ra sân) + lối vào qua hành lang | WC ngang | giếng trời | khách - ăn - bếp "
            "liền mạch phía sau, thang 2 vế dọc tường phải ở cuối nhà",
    "pros": ["PN1 sáng, ông bà nhìn ra sân trông cháu, gần cửa chính", "Khách - ăn - bếp ~28 m² riêng tư, nhìn ra giếng trời",
             "Hành lang = sảnh vào nhà, thẳng tới chân thang", "WC ngay cạnh PN1"],
    "cons": ["PN1 chịu ồn, bụi, khói xe ngoài sân", "Khách không nhìn ra sân; lấy sáng nhờ giếng trời + mặt hậu",
             "Lên Lầu 1 tới cuối nhà: hành lang Lầu 1 dài suốt nhà", "Cửa đi mặt tiền chỉ 0,8 m"],
    "walls": w.walls,
    "openings": w.openings + [front(500, 3300, "S1", WINDOW), front(3900, 4700, "D0", DOOR),
                              back(1000, 3600, "S2", WINDOW)],
    "rooms": [("PHÒNG NGỦ 1", (700, 3650)), ("WC", (2850, 4500)), ("G.TRỜI", (300, 6400)),
              ("KHÁCH + ĂN + BẾP", (2300, 10300))],
    "voids": [(200, 5500, 3700, 6700)],
    "labels": S["labels"] + [("H.LANG", (3850, 2500)), ("BẾP", (1500, 14000)), ("BÀN ĂN", (1600, 12600))],
    "furniture": [
        ("double_bed", 200, 2800, -90), ("nightstand", 200, 3300, -90), ("nightstand", 200, 1200, -90),
        ("wardrobe", 3700, 1000, 90),
        ("shower_tray", 1200, 5400, 180), ("wc", 1880, 5400, 180), ("wall_basin", 2750, 5400, 180),
        ("sofa_3_seat", 200, 9800, -90), ("coffee_table", 1500, 9250, -90), ("bookshelf", 3650, 8300, 90),
        ("dining_table_4", 1500, 10700, 0), ("kitchen_counter", 3700, 14800, 180), ("fridge", 200, 14800, -90)],
}
OPTIONS["PA4"].update(stairs=S["stairs"], outlines=S["outlines"])

# ------------------------------------------------------------------ PA5
w, y_pn = back_block(Walls(), 8900)
rooms, voids, wc = back_rooms(8900, y_pn)
OPTIONS["PA5"] = {
    "title": "PA5 - THANG CHỮ U DỌC NHÀ (2 VẾ SONG SONG)",
    "idea": "Khách trước hết bề ngang | thang U 2 vế chạy dọc tường phải (vế rộng 1,0 m = hành lang) | bếp + ăn "
            "cạnh thang | giếng trời | WC ngang | PN1",
    "pros": ["Thang ngắn (3,3 m), có chiếu nghỉ, đi êm", "Khách rộng hết 4,6 m, nhìn ra sân",
             "PN1 4,6 x 3,0 m, cửa sổ mặt hậu"],
    "cons": ["Thang chiếm 2,0 m bề ngang: dải bên trái thang chỉ còn 2,5 m cho bếp + ăn",
             "Lên Lầu 1 về phía mặt tiền (vế 2 quay ngược), phải vòng quanh lỗ thang để ra sau",
             "Bếp mở ra khách: cần hút mùi mạnh"],
    "walls": w.walls,
    "openings": w.openings + [front(500, 4500, "C1", SHOPFRONT), back(700, 3300, "S1", WINDOW)],
    "stairs": [((4300, 4300), 90, "left", {"kind": "u"})],
    "rooms": [("KHÁCH + ĂN + BẾP", (1800, 3900))] + rooms + [("PHÒNG NGỦ 1", (2400, 14600))],
    "voids": voids,
    "labels": [("BẾP + ĂN", (1000, 8550)), ("H.LANG", (3850, 10900))],
    "furniture": living(200, 4200, tv_x=4800) + kitchen(8850) + [("dining_table_4", 300, 4000, 0)] + wc
                 + bedroom(13300, 12700),
}

# ------------------------------------------------------------------ PA6
S = stair2(300)
w, y_pn = back_block(Walls(), 8350)
rooms, voids, wc = back_rooms(8350, y_pn)
OPTIONS["PA6"] = {
    "title": "PA6 - BẾP + ĂN Ở MẶT TIỀN, KHÁCH GIỮA NHÀ",
    "idea": "Bếp + ăn trước (chậu rửa nhìn ra sân) | khách giữa nhà nhìn ra giếng trời | thang 2 vế dọc tường "
            "phải | WC ngang | PN1",
    "pros": ["Vừa nấu vừa trông trẻ chơi ngoài sân", "Bếp sáng, thông gió tốt nhất; mùi bếp thoát ra trước",
             "Khách yên tĩnh, nhìn ra giếng trời qua vách kính", "Hành lang + PN1 như PA1"],
    "cons": ["Khách vào nhà đi qua khu bếp", "Mặt tiền lộ khu bếp (cần rèm / lam che)",
             "Khách chỉ sáng nhờ giếng trời"],
    "walls": w.walls,
    "openings": w.openings + [front(400, 2400, "S1", WINDOW), front(2750, 3650, "C1", GLASS_DOOR),
                              back(700, 3300, "S2", WINDOW)],
    "rooms": [("KHÁCH + ĂN + BẾP", (1300, 7900))] + rooms + [("PHÒNG NGỦ 1", (2400, 14600))],
    "voids": voids,
    "labels": S["labels"] + [("BẾP + ĂN", (1200, 4400)), ("H.LANG", (3850, 10300))],
    "furniture": [("kitchen_counter", 250, 200, 0), ("fridge", 200, 1700, -90), ("dining_table_4", 1200, 2300, 0)]
                 + living(4300, 8300) + wc + bedroom(13000, 12200),
}
OPTIONS["PA6"].update(stairs=S["stairs"], outlines=S["outlines"])

# ------------------------------------------------------------------ PA7
w, y_pn = back_block(Walls(), 8100)
rooms, voids, wc = back_rooms(8100, y_pn)
OPTIONS["PA7"] = {
    "title": "PA7 - THANG 1 VẾ THẲNG + KHO GẦM THANG, BẾP CÓ ĐẢO",
    "idea": "Thang 1 vế 20 bậc dọc tường phải sau mặt tiền | khách - ăn - bếp đảo liền mạch | giếng trời | WC ngang | PN1",
    "pros": ["Thang ngắn hơn PA1 0,74 m: bếp có đảo, PN1 sâu 3,8 m", "Gầm thang (đoạn cao > 2,1 m) làm kho",
             "Không gian chung rộng, nhìn xuyên từ sân tới giếng trời"],
    "cons": ["1 vế 20 bậc không chiếu nghỉ (quy chuẩn thường <= 18 bậc / vế): mệt, nguy hiểm cho trẻ + người già",
             "Bếp mở ra khách: cần hút mùi mạnh"],
    "walls": w.walls,
    "openings": w.openings + [front(500, 3400, "C1", SHOPFRONT), back(700, 3300, "S1", WINDOW)],
    "stairs": [((4300, 300), 90, "left")],
    "rooms": [("KHÁCH + ĂN + BẾP", (2300, 3900))] + rooms + [("PHÒNG NGỦ 1", (2400, 14600))],
    "voids": voids,
    "labels": [("BẾP + ĐẢO", (1000, 7900)), ("KHO", (3900, 4400)), ("H.LANG", (3850, 10100))],
    "furniture": living(200, 4200) + kitchen(8050) + [("kitchen_counter", 1900, 8000, -90),
                                                      ("dining_table_4", 1000, 5400, -90)] + wc
                 + bedroom(13200, 12400),
}


# ------------------------------------------------------------------ vẽ
async def yard(call):
    """Sân trước 5,0 x 4,6 m: tường rào 2 bên, cổng lùa, ô tô bên trái, sân chơi trẻ em bên phải."""
    for x0, x1 in ((0, 100), (4900, 5000)):
        await checked(call, "entity_create_polyline", points=[[x0, 0], [x0, -5000], [x1, -5000], [x1, 0]], closed=True)
    await checked(call, "entity_create_polyline", points=[[200, -5000], [4800, -5000], [4800, -4940], [200, -4940]],
                  closed=True)
    await checked(call, "entity_create_text", text="CỔNG LÙA 4,6 m", x=1900, y=-5350, height=150)
    await checked(call, "entity_create_polyline", points=[[400, -4700], [2200, -4700], [2200, -200], [400, -200]],
                  closed=True, color=5)
    await checked(call, "entity_create_polyline", points=[[600, -3500], [2000, -3500], [2000, -1300], [600, -1300]],
                  closed=True, color=5)
    await checked(call, "entity_create_text", text="Ô TÔ", x=1000, y=-2500, height=150)
    await checked(call, "entity_create_polyline", points=[[2500, -4600], [4700, -4600], [4700, -1500], [2500, -1500]],
                  closed=True, layer="HIDDEN")
    await checked(call, "entity_create_circle", cx=3600, cy=-3700, radius=500, color=3)
    await checked(call, "entity_create_text", text="SÂN CHƠI TRẺ EM", x=2600, y=-2000, height=140)
    await checked(call, "entity_create_text", text="cát", x=3450, y=-3750, height=120)
    await checked(call, "entity_create_text", text="SÂN TRƯỚC 5,0 x 4,6 m", x=1300, y=-5800, height=170)


async def main(ids):
    os.makedirs(OUT_T, exist_ok=True)
    async with session() as (client, call):
        for oid in ids:
            plan = await draw(call, OPTIONS[oid], intent=f"Tret - {oid}", level=0, stair=STAIR, site=yard,
                              area_note="DIỆN TÍCH (thông thủy; phòng không có vách tính cả thang + hành lang; "
                                        "G.TRỜI = giếng trời):")
            dxf = os.path.join(OUT_T, f"{oid}.dxf")
            await checked(call, "drawing_save_as", path=dxf)
            png = render_png(dxf, os.path.join(OUT_T, f"{oid}.png"), inches=(10.5, 15))
            rooms = {r["room"]["name"]: r["room"].get("area_text") for r in plan["rooms"]}
            print(oid, png, rooms, "omitted:", plan.get("omitted"), flush=True)
    if len(ids) > 1:
        contact_sheet(ids, OUT_T, os.path.join(OUT_T, "tret_so_sanh.png"), region=(-1300, -6200, 5600, 16800),
                      inches=(5.2, 17.3), cols=4)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(OPTIONS)))
