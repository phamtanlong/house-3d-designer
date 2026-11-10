"""Sinh các phương án mặt bằng Lầu 1 (nhà 5 x 15 m) bằng AutoCAD MCP (engine ezdxf).

Mỗi phương án -> cad/out/<id>.dxf (mở bằng AutoCAD) + cad/out/<id>.png (ảnh xem nhanh).
Toạ độ mm: gốc (0,0) là góc trái mặt tiền, x theo bề ngang (0 → 5000), y vào sâu (0 → 15000);
y < 0 là ban công / phía đường. Lầu 1 → lầu 2 cao 3400.

Chạy:  ~/.local/pipx/venvs/autocad-mcp-pro/bin/python cad/floor1_options.py [PA1 PA2 ...]
"""
import asyncio
import os
import sys

from mcp_call import ROOT, session

OUT = os.path.join(ROOT, "cad", "out")
SCALE = 50

# Vòng tường bao: trục cách mép ngoài 100 → tường 200 phủ 0..5000 x 0..15000.
# Offset dọc vòng (từ (100,100), ngược chiều kim đồng hồ): mặt tiền 0..4800, tường phải 4800..19600,
# mặt hậu 19600..24400 (x = 4900 - (off - 19600)), tường trái 24400..39200.
EXT = {"id": "EXT", "axis": [[100, 100], [4900, 100], [4900, 14900], [100, 14900]],
       "thickness": 200, "closed": True, "material": "brick"}

DOOR = {"kind": "door"}
GLASS_DOOR = {"kind": "window", "sill": 0, "height": 2700}
WINDOW = {"kind": "window", "sill": 900, "height": 1400}
HIGH_WINDOW = {"kind": "window", "sill": 1600, "height": 600}
GLASS = {"kind": "window", "sill": 0, "height": 3200}
# 20 bậc x 170 = 3400, mặt bậc 260; thang U = 2 vế x 10 bậc
STAIR = {"width": 1100, "risers": 20, "riser_height": 170, "going": 260, "kind": "u"}


def front(x0, x1, tag, kind):
    return {"id": tag, "tag": tag, "wall": "EXT", "offset": x0 - 100, "width": x1 - x0, **kind}


def back(x0, x1, tag, kind):
    return {"id": tag, "tag": tag, "wall": "EXT", "offset": 19600 + (4900 - x1), "width": x1 - x0, **kind}


class Walls:
    """Vách ngăn 100; `op()` đặt lỗ mở theo toạ độ tuyệt đối dọc vách."""

    def __init__(self):
        self.walls, self.openings, self._start = [EXT], [], {}

    def add(self, id_, a, b):
        self.walls.append({"id": id_, "axis": [list(a), list(b)], "thickness": 100, "material": "aac"})
        self._start[id_] = (a, 0 if a[1] == b[1] else 1)
        return self

    def op(self, wall_id, u0, u1, tag, kind):
        a, k = self._start[wall_id]
        self.openings.append({"id": tag, "tag": tag, "wall": wall_id, "offset": u0 - a[k], "width": u1 - u0, **kind})
        return self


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


# ------------------------------------------------------------------ vẽ
async def checked(call, tool, **args):
    res = await call(tool, **args)
    if isinstance(res, dict) and res.get("ok") is False:
        raise RuntimeError(f"{tool}: {res.get('message')}")
    return res


async def draw(call, oid, opt):
    await checked(call, "drawing_new", bootstrap=True)
    spec = {
        "sheet": {"intent": f"Lau 1 - {oid}", "sheet_size": "A3", "scale": SCALE},
        "lang": "en",
        "walls": opt["walls"],
        "openings": opt["openings"],
        "rooms": [{"id": f"R{k + 1}", "name": n, "number": f"1.{k + 1:02d}", "at": list(p)}
                  for k, (n, p) in enumerate(opt["rooms"])],
    }
    plan = await checked(call, "arch_plan_from_spec", spec=spec)
    for k, ((x, y), deg, turn) in enumerate(opt["stairs"]):
        await checked(call, "arch_stair", stair_id=f"ST{k + 1}", start_x=x, start_y=y, direction_deg=deg,
                      turn=turn, scale=SCALE, **STAIR)
    for name, x, y, rot in opt["furniture"]:
        await checked(call, "arch_catalogue_insert", name=name, x=x, y=y, rotation=rot)
    # Ban công trước 1,2 m: lan can 2 lớp
    await checked(call, "entity_create_polyline", points=[[0, 0], [0, -1200], [5000, -1200], [5000, 0]], color=4)
    await checked(call, "entity_create_polyline", points=[[100, 0], [100, -1100], [4900, -1100], [4900, 0]], color=4)
    await checked(call, "entity_create_text", text="BAN CÔNG  5,8 m²", x=1700, y=-750, height=150)
    # Giếng trời: ô trống có dấu X
    for x0, y0, x1, y1 in opt["voids"]:
        await checked(call, "entity_create_line", x1=x0, y1=y0, x2=x1, y2=y1, color=8, linetype="HIDDEN")
        await checked(call, "entity_create_line", x1=x0, y1=y1, x2=x1, y2=y0, color=8, linetype="HIDDEN")
    await checked(call, "arch_dimension_chains", sides=["left", "top"], scale=SCALE)
    # Thuyết minh bên phải bản vẽ
    areas = [f"  {r['room']['number']}  {r['room']['name']}: {r['room'].get('area_text', '')}" for r in plan["rooms"]]
    lines = ([opt["title"], "", opt["idea"], "", "DIỆN TÍCH (thông thủy; SẢNH gồm cả thang + hành lang; G.TRỜI = giếng trời):"] + areas
             + ["", "ƯU ĐIỂM:"] + [f"  + {p}" for p in opt["pros"]]
             + ["", "NHƯỢC ĐIỂM:"] + [f"  - {c}" for c in opt["cons"]])
    await checked(call, "entity_create_mtext", text="\\P".join(lines), x=6200, y=14800, width=6200, height=170)
    return plan


def render_png(oid, png, region=None, inches=(10.5, 14), dpi=170):
    """Vẽ file DXF đã lưu ra PNG kiểu bản in: nền trắng, nét đen.

    view_screenshot / drawing_export_pdf của MCP chỉ có nền tối và không có tuỳ chọn nền,
    nên ảnh được vẽ bằng chính bộ vẽ ezdxf của server, cấu hình nền trắng.
    region = (x0, y0, x1, y1) mm để chỉ vẽ một vùng.
    """
    import ezdxf
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend

    doc = ezdxf.readfile(os.path.join(OUT, f"{oid}.dxf"))
    fig = plt.figure(figsize=inches)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_axis_off()
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    if region:
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlim(region[0], region[2])
        ax.set_ylim(region[1], region[3])
    fig.savefig(png, dpi=dpi, facecolor="white")
    plt.close(fig)
    return png


async def main(ids):
    os.makedirs(OUT, exist_ok=True)
    async with session() as (client, call):
        for oid in ids:
            plan = await draw(call, oid, OPTIONS[oid])
            await checked(call, "drawing_save_as", path=os.path.join(OUT, f"{oid}.dxf"))
            png = render_png(oid, os.path.join(OUT, f"{oid}.png"))
            rooms = {r["room"]["name"]: r["room"].get("area_text") for r in plan["rooms"]}
            print(oid, png, rooms, "omitted:", plan.get("omitted"), "critique:", plan.get("critique"), flush=True)
    if len(ids) > 1:
        contact_sheet(ids)


def contact_sheet(ids):
    """Ghép mặt bằng các phương án (không kèm thuyết minh) thành 1 ảnh ngang để so sánh."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont

    crops = []
    for oid in ids:
        path = render_png(oid, os.path.join(OUT, f"_{oid}_plan.png"), region=(-1300, -1500, 5600, 16800),
                          inches=(5.2, 13), dpi=150)
        im = Image.open(path).convert("RGB")
        os.remove(path)
        x0, y0, x1, y1 = ImageChops.invert(im).getbbox()      # bỏ lề trắng
        crops.append(im.crop((max(0, x0 - 40), max(0, y0 - 20), min(im.width, x1 + 40), min(im.height, y1 + 20))))
    head = 90
    h = max(c.height for c in crops) + head
    sheet = Image.new("RGB", (sum(c.width for c in crops), h), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=56)
    x = 0
    for oid, c in zip(ids, crops):
        sheet.paste(c, (x, head))
        draw.text((x + c.width // 2, head // 2), oid, fill="black", font=font, anchor="mm")
        x += c.width
    path = os.path.join(OUT, "lau1_so_sanh.png")
    sheet.save(path)
    print("contact sheet:", path)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1:] or list(OPTIONS)))
