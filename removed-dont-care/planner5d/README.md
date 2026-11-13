# Lấy model 3D từ Planner5D

## Cách hoạt động (nguồn dữ liệu)

Mở editor Planner5D, mở DevTools → tab Network, chuyển sang chế độ **3D** sẽ thấy 3
loại request chứa toàn bộ dữ liệu:

| Dữ liệu | URL | Nội dung |
|---|---|---|
| Scene/project | `GET https://planner5d.com/api/project/{hash}` | Tường, sàn, danh sách đồ, vị trí `x/y/z` (mm), xoay `a`, tỷ lệ `sX/sY/sZ`, màu + texture override |
| Geometry từng món | `GET https://static.planner5d.com/js/3d/{item_id}.js` | JSON **Three.js Geometry v3.1** (`vertices`, `faces`, `uvs`, `normals`, `materials`) |
| Texture | `GET https://static.planner5d.com/materials/{tex}/diffuse.{tex}.webp` (+ `roughness`) | Ảnh WebP (diffuse/roughness) |

`hash` lấy từ URL editor (`key=...`). `item_id` nằm trong `project.json` tại các
phần tử `className: "Ns" | "Window" | "Door"` (vd `s/3933`, `75`, `122`, `210`).

## File trong thư mục này

- `fetch_planner5d.py` — tải project + mọi model + mọi texture về `assets/`.
- `convert_planner5d.py` — chuyển model JSON → `assets/obj/*.obj` + `*.mtl`,
  texture → `assets/textures_png/*.png`.
- `assets/project.json` — scene gốc (nguồn sự thật: kích thước phòng, vị trí đồ).
- `assets/manifest.json` — danh sách item id + texture đã tải.

## Cách dùng

```bash
# 1. Tải về (hash mặc định = project nhà; có thể truyền hash khác)
python3 planner5d/fetch_planner5d.py [HASH]

# 2. Chuyển sang OBJ/MTL (import được vào Blender, three.js OBJLoader, AutoCAD)
python3 planner5d/convert_planner5d.py
```

Kết quả trong `planner5d/assets/obj/`: mỗi món đồ 1 cặp `.obj` + `.mtl`.

## Định dạng faces (Three.js Geometry v3.1)

Mỗi mặt mã hoá biến đổi trong mảng `faces` (int phẳng):

```
type  = faces[off++]          # bit0=quad, bit1=hasMaterial,
                              # bit3=hasFaceVertexUv, bit5=hasFaceVertexNormal
verts = 4 hoặc 3 chỉ số đỉnh
materialIndex (nếu bit1)
UV: n_uv_layers lớp × (4 hoặc 3) chỉ số UV (nếu bit3)
normal: 4 hoặc 3 chỉ số (nếu bit5)
```

Quad tách thành 2 tam giác `(a,b,d)` và `(b,c,d)`. Lớp UV 0 dùng cho `map_Kd`.
