#!/usr/bin/env python3
"""Tải toàn bộ dữ liệu 3D từ một project Planner5D về local để dùng dần.

Nguồn dữ liệu (tìm được bằng cách bắt network khi mở editor):
  1. Project/scene JSON : GET https://planner5d.com/api/project/{hash}
     Chứa tường, sàn, vị trí/xoay/tỷ lệ đồ nội thất, màu/vật liệu override.
  2. Geometry từng món  : GET https://static.planner5d.com/js/3d/{item_id}.js
     Là JSON theo định dạng Three.js Geometry v3.1 (vertices/faces/uvs/normals).
  3. Texture             : GET https://static.planner5d.com/materials/{tex}/diffuse.{tex}.webp
                              .../{tex}/roughness.{tex}.roughness.webp

Cách dùng:
  python planner5d/fetch_planner5d.py [PROJECT_HASH]
Mặc định dùng hash trong URL Planner5D của dự án nhà.
"""
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "assets"
MODELS = OUT / "models"
TEXTURES = OUT / "textures"

PROJECT_HASH = "3d7afc88431353f82e2311f26701164d"

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"}


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def walk(o, item_ids, tex_names):
    """Thu thập item id (Ns/Window/Door) và tên texture từ materials."""
    if isinstance(o, dict):
        cls = o.get("className")
        if cls in ("Ns", "Window", "Door") and "id" in o:
            item_ids.add(o["id"])
        mats = o.get("materials")
        if isinstance(mats, list):
            for m in mats:
                if isinstance(m, dict) and m.get("texture"):
                    tex_names.add(m["texture"])
        elif isinstance(mats, dict):
            for v in mats.values():
                if isinstance(v, dict) and v.get("texture"):
                    tex_names.add(v["texture"])
        for v in o.values():
            walk(v, item_ids, tex_names)
    elif isinstance(o, list):
        for v in o:
            walk(v, item_ids, tex_names)


def main() -> int:
    project_hash = sys.argv[1] if len(sys.argv) > 1 else PROJECT_HASH
    MODELS.mkdir(parents=True, exist_ok=True)
    TEXTURES.mkdir(parents=True, exist_ok=True)

    # 1. Project JSON
    print(f"[1/4] Tải project JSON {project_hash} ...")
    proj_bytes = fetch(f"https://planner5d.com/api/project/{project_hash}")
    proj = json.loads(proj_bytes)
    (OUT / "project.json").write_bytes(proj_bytes)
    data = proj["items"][0]["data"]

    item_ids, tex_names = set(), set()
    walk(data, item_ids, tex_names)
    print(f"      {len(item_ids)} item 3D, {len(tex_names)} texture trong project")

    # 2. Model geometry
    print(f"[2/4] Tải {len(item_ids)} model geometry ...")
    for i, item_id in enumerate(sorted(item_ids), 1):
        safe = item_id.replace("/", "_")
        dst = MODELS / f"{safe}.json"
        if dst.exists() and dst.stat().st_size > 0:
            # resume: vẫn quét texture trong file đã có
            try:
                m = json.loads(dst.read_text())
                for mat in m.get("materials", []):
                    for k, v in mat.items():
                        if "map" in k.lower() and isinstance(v, str):
                            tex_names.add(v)
            except Exception:
                pass
            print(f"      [{i}/{len(item_ids)}] {item_id} (đã có, bỏ qua)")
            continue
        url = f"https://static.planner5d.com/js/3d/{item_id}.js"
        try:
            body = fetch(url)
            dst.write_bytes(body)
            # quét thêm texture được model tự khai báo (mapDiffuse/...)
            m = json.loads(body)
            for mat in m.get("materials", []):
                for k, v in mat.items():
                    if "map" in k.lower() and isinstance(v, str):
                        tex_names.add(v)
            print(f"      [{i}/{len(item_ids)}] {item_id} -> {safe}.json ({len(body)} B)")
        except Exception as e:  # noqa: BLE001
            print(f"      [!!] {item_id}: {e}")

    # 3. Textures (diffuse + roughness)
    print(f"[3/4] Tải texture ({len(tex_names)} loại) ...")
    ok = fail = 0
    for tex in sorted(tex_names):
        # URL đúng: diffuse.{tex}.webp và roughness.{tex}.roughness.webp
        for suffix, name in (
            ("diffuse", "diffuse"),
            ("roughness", "roughness"),
        ):
            url = (
                f"https://static.planner5d.com/materials/{tex}/{name}.{tex}.webp"
                if suffix == "diffuse"
                else f"https://static.planner5d.com/materials/{tex}/roughness.{tex}.roughness.webp"
            )
            dst = TEXTURES / f"{tex}__{suffix}.webp"
            if dst.exists():
                continue
            try:
                body = fetch(url)
                dst.write_bytes(body)
                ok += 1
            except Exception as e:  # noqa: BLE001
                fail += 1
    print(f"      texture OK={ok} fail={fail}")

    # 4. Ghi manifest
    manifest = {
        "project_hash": project_hash,
        "project_name": proj["items"][0].get("name"),
        "item_ids": sorted(item_ids),
        "textures": sorted(tex_names),
    }
    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2)
    )
    print(f"[4/4] Xong. Lưu tại {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
