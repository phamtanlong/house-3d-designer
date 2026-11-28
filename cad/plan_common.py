"""Phần dùng chung cho các script phương án mặt bằng (nhà 5 x 15 m) vẽ bằng AutoCAD MCP (engine ezdxf).

Toạ độ mm: gốc (0,0) là góc trái mặt tiền, x theo bề ngang (0 → 5000), y vào sâu (0 → 15000);
y < 0 là phía đường (ban công ở lầu, sân trước ở trệt).
"""
import os
import textwrap

from mcp_call import ROOT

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


async def checked(call, tool, **args):
    res = await call(tool, **args)
    if isinstance(res, dict) and res.get("ok") is False:
        raise RuntimeError(f"{tool}: {res.get('message')}")
    return res


async def draw(call, opt, *, intent, level, stair, area_note, site=None):
    """Vẽ một phương án vào bản vẽ mới.

    opt: walls, openings, rooms [(tên, điểm đặt nhãn)], stairs [((x, y), hướng, rẽ[, {ghi đè thông số thang}])],
         furniture [(tên catalogue, x, y, góc)], voids [ô trống gạch chéo], outlines [đa giác kín, vd. chiếu nghỉ],
         hidden [đa giác kín nét đứt, vd. phần thang trên mặt cắt], lines [đường hở, vd. đường đi thang],
         labels [(chữ, (x, y))], title / idea / pros / cons (thuyết minh).
    stair: thông số thang mặc định của tầng; site(call): vẽ phần ngoài nhà (ban công, sân trước).
    """
    await checked(call, "drawing_new", bootstrap=True)
    spec = {
        "sheet": {"intent": intent, "sheet_size": "A3", "scale": SCALE},
        "lang": "en",
        "walls": opt["walls"],
        "openings": opt["openings"],
        "rooms": [{"id": f"R{k + 1}", "name": n, "number": f"{level}.{k + 1:02d}", "at": list(p)}
                  for k, (n, p) in enumerate(opt["rooms"])],
    }
    plan = await checked(call, "arch_plan_from_spec", spec=spec)
    for k, ((x, y), deg, turn, *over) in enumerate(opt["stairs"]):
        await checked(call, "arch_stair", stair_id=f"ST{k + 1}", start_x=x, start_y=y, direction_deg=deg,
                      turn=turn, scale=SCALE, **{**stair, **(over[0] if over else {})})
    for name, x, y, rot in opt["furniture"]:
        await checked(call, "arch_catalogue_insert", name=name, x=x, y=y, rotation=rot)
    if site:
        await site(call)
    # Giếng trời / ô thông tầng: gạch chéo nét đứt
    for x0, y0, x1, y1 in opt["voids"]:
        await checked(call, "entity_create_line", x1=x0, y1=y0, x2=x1, y2=y1, color=8, linetype="HIDDEN")
        await checked(call, "entity_create_line", x1=x0, y1=y1, x2=x1, y2=y0, color=8, linetype="HIDDEN")
    for pts in opt.get("outlines", []):
        await checked(call, "entity_create_polyline", points=[list(p) for p in pts], closed=True)
    for pts in opt.get("hidden", []):
        await checked(call, "entity_create_polyline", points=[list(p) for p in pts], closed=True, layer="HIDDEN")
    for pts in opt.get("lines", []):
        await checked(call, "entity_create_polyline", points=[list(p) for p in pts], closed=False)
    for text, (x, y) in opt.get("labels", []):
        await checked(call, "entity_create_text", text=text, x=x, y=y, height=130)
    await checked(call, "arch_dimension_chains", sides=["left", "top"], scale=SCALE)
    # Thuyết minh bên phải bản vẽ. Tự ngắt dòng: bộ vẽ ezdxf làm mất dấu xuống dòng sau dòng MTEXT tự gãy.
    areas = [f"  {r['room']['number']}  {r['room']['name']}: {r['room'].get('area_text', '')}" for r in plan["rooms"]]
    lines = ([opt["title"], "", opt["idea"], "", area_note] + areas
             + ["", "ƯU ĐIỂM:"] + [f"  + {p}" for p in opt["pros"]]
             + ["", "NHƯỢC ĐIỂM:"] + [f"  - {c}" for c in opt["cons"]])
    lines = [part for line in lines for part in (textwrap.wrap(line, 62, subsequent_indent="     ") or [""])]
    await checked(call, "entity_create_mtext", text="\\P".join(lines), x=6200, y=14800, width=12000, height=170)
    return plan


def render_png(dxf, png, region=None, inches=(10.5, 14), dpi=170):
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

    doc = ezdxf.readfile(dxf)
    fig = plt.figure(figsize=inches)
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_axis_off()
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    if region:      # finalize của ezdxf tự đổi khổ hình theo bản vẽ: đặt lại để mọi file cùng một tỉ lệ
        fig.set_size_inches(inches)
        ax.set_aspect("equal", adjustable="box")
        ax.set_xlim(region[0], region[2])
        ax.set_ylim(region[1], region[3])
    fig.savefig(png, dpi=dpi, facecolor="white")
    plt.close(fig)
    return png


def contact_sheet(ids, out_dir, sheet_png, region, inches, cols=None):
    """Ghép mặt bằng các phương án (không kèm thuyết minh) thành 1 ảnh lưới để so sánh."""
    from PIL import Image, ImageChops, ImageDraw, ImageFont

    crops = []
    for oid in ids:
        path = render_png(os.path.join(out_dir, f"{oid}.dxf"), os.path.join(out_dir, f"_{oid}_plan.png"),
                          region=region, inches=inches, dpi=150)
        im = Image.open(path).convert("RGB")
        os.remove(path)
        x0, y0, x1, y1 = ImageChops.invert(im).getbbox()      # bỏ lề trắng
        crops.append(im.crop((max(0, x0 - 40), max(0, y0 - 20), min(im.width, x1 + 40), min(im.height, y1 + 20))))
    cols = cols or len(crops)
    rows = [crops[i:i + cols] for i in range(0, len(crops), cols)]
    head = 90
    cw = max(c.width for c in crops)
    rh = max(c.height for c in crops) + head
    sheet = Image.new("RGB", (cw * cols, rh * len(rows)), "white")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=56)
    for k, (oid, c) in enumerate(zip(ids, crops)):
        x, y = (k % cols) * cw, (k // cols) * rh
        sheet.paste(c, (x + (cw - c.width) // 2, y + head))
        draw.text((x + cw // 2, y + head // 2), oid, fill="black", font=font, anchor="mm")
    sheet.save(sheet_png)
    print("contact sheet:", sheet_png)
