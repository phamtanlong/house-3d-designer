# Project memory — Nhà ống 5×15 m (Vietnamese tube house)

Read this first in every new session. Reply to the user in Vietnamese.

## User's working rules
- **2D first, 3D only on explicit request.** Iterate on 2D floor plans (feedback round) to save tokens. Do NOT regenerate/modify the 3D model (`index.html`) unless the user explicitly says to make the 3D model.
- 2D drawings: **white background, black lines** (normal printed-drawing look). The user rejected the dark AutoCAD-style background.
- "Tầng 1" = **Lầu 1** (first upper floor), not the ground floor.

## Brief (from the user)
- Lot 5 × 20 m: house 5 × 15 m + 5 m front yard (car parking + kids' play area). Both side walls are party walls (no side windows).
- 1 trệt + 2 lầu + tum.
  - Trệt: phòng khách, bếp, 1 phòng ngủ, 1 WC
  - Lầu 1: 2 phòng ngủ, 1 WC, 1 phòng đọc sách
  - Lầu 2: 2 phòng ngủ, 1 WC, 1 nhà kho
  - Tum: phòng thờ, phòng giặt, sân phơi đồ
- Floor heights used so far: trệt 3.6 m, lầu 3.4 m, tum 3.0 m.

## Current status
- `index.html` — 3D concept (Three.js, single file, opens by double-click; needs internet for CDN). Layout = same as 2D option PA1 on Lầu 1/Lầu 2. Layout untouched since the 2D workflow started; visual update on user request: procedural canvas textures (plaster walls, wood planks, tiles, pavers, granite, grass, asphalt) via `worldUV` (UV in metres, `size` = metres per texture tile), dark edge outlines on walls/slabs/stair treads, and the "Bỏ 2 tường bên" toggle hides both side walls + both yard walls + both neighbours.
- Lầu 1: 5 options PA1–PA5 drawn in 2D, **waiting for user feedback** (user has not chosen yet):
  - PA1 like 3D: front bedroom + balcony | U-stair + WC (1.2 m wide) mid | reading room beside lightwell | back bedroom
  - PA2 reading room at the front + balcony; bedrooms mid (lit only via lightwell) and back
  - PA3 U-stair rotated across the width (2.2 m deep), square WC 2.0×2.25, larger reading room
  - PA4 big lightwell between stair/corridor/reading room; WC at back facade with window; small back bedroom
  - PA5 open reading room (library) off the corridor; back bedroom with rear loggia
  - PA2/PA3/PA4 change stair or WC position → would affect all other floors.
- Next: apply the user's feedback on Lầu 1, then do the other floors in 2D the same way.

## Tooling
- AutoCAD MCP (`autocad-mcp-pro` 1.8.0, https://github.com/U-C4N/Autocad-MCP) installed via `pipx --python python3.12 "autocad-mcp-pro[pdf]"`; venv python: `~/.local/pipx/venvs/autocad-mcp-pro/bin/python`.
- Registered in `.omp/mcp.json` as server `autocad` (headless ezdxf backend, `ALLOWED_PATHS` = this project only, `DISCOVERY_MODE=search` → call tools through `search_tools` / `describe_tool` / `call_tool`). No AutoCAD on this Mac.
- `cad/mcp_call.py` — stdio MCP client using the same config (`session()` helper; CLI: `python cad/mcp_call.py <tool> '<json>'`).
- `cad/floor1_options.py` — all Lầu 1 options as data (walls/openings/stairs/rooms/furniture/notes). Run:
  `~/.local/pipx/venvs/autocad-mcp-pro/bin/python cad/floor1_options.py [PA1 ...]`
  Output in `cad/out/`: `PA*.dxf` (opens in AutoCAD), `PA*.png` (plan + notes), `lau1_so_sanh.png` (side-by-side comparison).
- Drawing conventions in the script: units mm; origin = front-left outer corner; x across (0→5000), y into depth (0→15000), y<0 = balcony/street. Exterior ring axis inset 100 (wall 200), partitions 100. U-stair 20 risers × 170, going 260, flight width 1100.
- Tools used: `drawing_new`, `arch_plan_from_spec` (rooms need non-empty `number`; areas are measured, never typed), `arch_stair` (kind `u`), `arch_catalogue_insert` (rotation 0 = back on a bottom wall; 180 top wall; -90 left wall; 90 right wall), `entity_create_polyline/line/text/mtext`, `arch_dimension_chains` (left+top; bottom collides with the balcony), `drawing_save_as`.
- Gotchas: MCP `view_screenshot` and `drawing_export_pdf` render dark background only → PNGs are rendered from the saved DXF with ezdxf `Configuration(background_policy=WHITE, color_policy=BLACK)` (`render_png` in the script). Room labels are anchored at their top-left; narrow lightwells are labelled `G.TRỜI`. `arch_stair` with direction 180 draws the "UP" text upside down (cosmetic).
