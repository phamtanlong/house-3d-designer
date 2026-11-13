#!/usr/bin/env python3
"""Chuyển model Planner5D (JSON Three.js Geometry v3.1) sang OBJ + MTL.

Định dạng nguồn (khớp code parse của THREE.JSONLoader r80):
  - vertices: mảng float phẳng, 3 float = 1 đỉnh.
  - normals : mảng float phẳng, 3 float = 1 pháp tuyến.
  - uvs     : danh sách các lớp UV, mỗi lớp là mảng float phẳng (u,v,...).
  - faces   : mảng int phẳng, mỗi mặt mã hoá biến đổi:
        type (bit0=quad, bit1=hasMaterial, bit3=hasFaceVertexUv,
              bit5=hasFaceVertexNormal, ...), rồi chỉ số đỉnh, chỉ số
        material, chỉ số UV (mỗi lớp), chỉ số normal...
  - materials: màu colorDiffuse + mapDiffuse (tên texture).

Dùng: python planner5d/convert_planner5d.py
Đọc planner5d/assets/models/*.json -> ghi *.obj, *.mtl; texture -> PNG.
"""
import json
import sys
from pathlib import Path

try:
    from PIL import Image
    HAVE_PIL = True
except ImportError:
    HAVE_PIL = False

ROOT = Path(__file__).resolve().parent
MODELS = ROOT / "assets" / "models"
TEXTURES = ROOT / "assets" / "textures"
OUT = ROOT / "assets" / "obj"
PNG = ROOT / "assets" / "textures_png"


def bit(v, p):
    return bool(v & (1 << p))


def parse_faces(faces, n_uv_layers):
    """Trả về danh sách tam giác: dict(pos=[i0,i1,i2], uv=[...], normal=[...], mat)."""
    tris = []
    off = 0
    n = len(faces)
    while off < n:
        type_ = faces[off]; off += 1
        is_quad = bit(type_, 0)
        has_mat = bit(type_, 1)
        has_uv = bit(type_, 3)
        has_n = bit(type_, 5)
        verts = faces[off:off + (4 if is_quad else 3)]; off += 4 if is_quad else 3
        mat = faces[off] if has_mat else -1
        if has_mat:
            off += 1
        # UV: n_uv_layers lớp, mỗi lớp 4 hoặc 3 chỉ số
        uv_layers = []
        if has_uv:
            for _ in range(n_uv_layers):
                cnt = 4 if is_quad else 3
                uv_layers.append(faces[off:off + cnt]); off += cnt
        # Normal: 4 hoặc 3 chỉ số
        normals = []
        if has_n:
            cnt = 4 if is_quad else 3
            normals = faces[off:off + cnt]; off += cnt
        if is_quad:
            for tri in ((0, 1, 3), (1, 2, 3)):
                tris.append({
                    "pos": [verts[tri[0]], verts[tri[1]], verts[tri[2]]],
                    "uv": [uv_layers[0][tri[0]], uv_layers[0][tri[1]], uv_layers[0][tri[2]]] if uv_layers else None,
                    "normal": [normals[tri[0]], normals[tri[1]], normals[tri[2]]] if normals else None,
                    "mat": mat,
                })
        else:
            tris.append({
                "pos": verts[:3],
                "uv": uv_layers[0][:3] if uv_layers else None,
                "normal": normals[:3] if normals else None,
                "mat": mat,
            })
    return tris


def f3(arr, i):
    return (arr[i * 3], arr[i * 3 + 1], arr[i * 3 + 2])


def f2(arr, i):
    return (arr[i * 2], arr[i * 2 + 1])


def rgb01_to_mtl(c):
    """colorDiffuse [r,g,b] 0..1 -> 'r g b' 0..255."""
    return " ".join(str(max(0, min(255, round(x * 255)))) for x in c)


def convert_one(json_path: Path) -> None:
    d = json.loads(json_path.read_text())
    scale = d.get("scale", 1) or 1
    vertices = d["vertices"]
    normals = d.get("normals", [])
    uvs = d.get("uvs", [])
    faces = d["faces"]
    materials = d.get("materials", [])
    n_uv_layers = len(uvs)

    tris = parse_faces(faces, n_uv_layers)

    # Xây OBJ: dedup theo bộ (v, uv, vn)
    v_list, vt_list, vn_list = [], [], []
    v_map, vt_map, vn_map = {}, {}, {}
    corners = []  # (v_idx, vt_idx, vn_idx) 1-based

    for t in tris:
        corner_idx = []
        for k in range(3):
            pi = t["pos"][k]
            vkey = f3(vertices, pi)
            if vkey not in v_map:
                v_map[vkey] = len(v_list) + 1
                v_list.append(vkey)
            vi = v_map[vkey]

            vt_i = ""
            if t["uv"] is not None:
                ukey = f2(uvs[0], t["uv"][k])
                if ukey not in vt_map:
                    vt_map[ukey] = len(vt_list) + 1
                    vt_list.append(ukey)
                vt_i = str(vt_map[ukey])

            vn_i = ""
            if t["normal"] is not None:
                nkey = f3(normals, t["normal"][k])
                if nkey not in vn_map:
                    vn_map[nkey] = len(vn_list) + 1
                    vn_list.append(nkey)
                vn_i = str(vn_map[nkey])
            corner_idx.append(f"{vi}/{vt_i}/{vn_i}")
        corners.append((corner_idx, t["mat"]))

    obj_lines = [f"# {json_path.stem} (Planner5D)"]
    for (x, y, z) in v_list:
        obj_lines.append(f"v {x * scale:.6f} {y * scale:.6f} {z * scale:.6f}")
    for (u, v) in vt_list:
        obj_lines.append(f"vt {u:.6f} {v:.6f}")  # OBJ dùng gốc toạ độ đáy-trái, giống three.js
    for (nx, ny, nz) in vn_list:
        obj_lines.append(f"vn {nx:.6f} {ny:.6f} {nz:.6f}")

    # Gộp mặt theo material
    mtl_lines = []
    mtl_names = []
    for i, m in enumerate(materials):
        name = m.get("DbgName") or f"material_{i}"
        mtl_names.append(name)
        kd = m.get("colorDiffuse", [1, 1, 1])
        mtl_lines.append(f"newmtl {name}")
        mtl_lines.append(f"Kd {rgb01_to_mtl(kd)}")
        mapdiff = m.get("mapDiffuse")
        if mapdiff:
            mtl_lines.append(f"map_Kd ../textures_png/{mapdiff}__diffuse.png")
        mtl_lines.append("")

    # Ghi theo nhóm material
    by_mat = {}
    for c, m in corners:
        by_mat.setdefault(m, []).append(c)
    for m in sorted(by_mat):
        name = mtl_names[m] if 0 <= m < len(mtl_names) else f"material_{m}"
        obj_lines.append(f"usemtl {name}")
        for c in by_mat[m]:
            obj_lines.append("f " + " ".join(c))

    obj_path = OUT / f"{json_path.stem}.obj"
    mtl_path = OUT / f"{json_path.stem}.mtl"
    obj_path.parent.mkdir(parents=True, exist_ok=True)
    obj_lines.insert(1, f"mtllib {json_path.stem}.mtl")
    obj_path.write_text("\n".join(obj_lines) + "\n")
    mtl_path.write_text("\n".join(mtl_lines) + "\n")
    return len(v_list), len(tris)


def convert_textures():
    """Chuyển mọi texture diffuse .webp -> .png (Pillow)."""
    PNG.mkdir(parents=True, exist_ok=True)
    done = 0
    for wp in sorted(TEXTURES.glob("*__diffuse.webp")):
        png = PNG / (wp.stem + ".png")
        if png.exists():
            continue
        if HAVE_PIL:
            Image.open(wp).convert("RGB").save(png)
        else:
            print("  [!!] thiếu Pillow, bỏ qua chuyển PNG:", wp.name)
        done += 1
    return done


def main() -> int:
    json_files = sorted(MODELS.glob("*.json"))
    total_v = total_t = 0
    for jf in json_files:
        v, t = convert_one(jf)
        total_v += v
        total_t += t
        print(f"  {jf.stem:<16s} -> obj ({v} v, {t} tri)")
    npng = convert_textures()
    print(f"Xong: {len(json_files)} model, {total_v} đỉnh, {total_t} tam giác, {npng} texture PNG")
    return 0


if __name__ == "__main__":
    sys.exit(main())
