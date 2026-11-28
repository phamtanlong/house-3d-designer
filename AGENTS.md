# Repository Guidelines

Read this first in every new session. **Reply to the user in Vietnamese.** Code comments, UI text, and room names are Vietnamese; identifiers are English.

## Project Overview

This repo holds the design for a Vietnamese tube house (nhà ống) 5 × 15 m. It produces two deliverables:
- **2D floor-plan options** (`cad/*.py` → DXF + PNG). This is the main workflow: the user picks among options in feedback rounds.
- **3D concept** (`index.html`): a single Three.js file you open in a browser.

### User's working rules
- **2D first, 3D only on explicit request.** Iterate on 2D plans to save tokens. Do NOT touch `index.html` unless the user explicitly asks for 3D work.
- 2D drawings: **white background, black lines** (printed-drawing look). The user rejected the dark AutoCAD-style background.
- "Tầng 1" = **Lầu 1** (first upper floor), not the ground floor.

### Brief (from the user)
- Lot 5 × 20 m: house 5 × 15 m plus a 5 m front yard (car parking and a kids' play area). Both side walls are party walls, so there are no side windows.
- 1 trệt + 1 lầu + tum. **Lầu 2 was removed** on 2026-11-13. Its rooms (2 PN, WC, kho) are dropped, not moved, unless the user says otherwise.
  - Trệt: phòng khách, bếp, 1 phòng ngủ, 1 WC
  - Lầu 1: 2 phòng ngủ, 1 WC, 1 phòng đọc sách
  - Tum (directly above Lầu 1): phòng thờ, phòng giặt, sân phơi đồ
- Floor heights: trệt 3.6 m, lầu 3.4 m, tum 3.0 m.

### Crosswise stair round (user, 2026-11-28) — overrides the stair rules below
- The user asked to **ignore the current 3D** (`index.html`, `pa6.html`) and redo 10 options with a **crosswise stair** ("cầu thang ngang nhà"): the first step is in the **left half of the living room** (x < 2500, left as seen from the street = 2D x) and the stair climbs **toward the right wall**.
- Extra requirements: the **reading room is a separate room touching the balcony** (Lầu 1 front); the Trệt back facade **keeps an emergency exit door**.
- Still applied: crosswise WC, 1 m corridor = flight width (left band x 200–1200), no separate lightwell (only the skylight over the stair hole), Lầu 1 → tum stair stacked on the Trệt stair.
- `cad/ngang_options.py` draws PA1–PA10, each with **Trệt + Lầu 1** (PA7 also **Tum**), into `cad/out/ngang/` (`PA<n>_tret|lau1|tum.dxf|png`, `PA<n>.png` = all floors at the same scale + notes, `ngang_so_sanh.png`). Stair types are hand-drawn (`U2`, `UW`, `L`, `LW`, `U3`; 20 risers, going 260, flight 1000); on Trệt the part above the cut (after `CUT` = 8 treads) is dashed via the new `draw()` key `hidden`. Back zones: `bz_window` (WC + bedroom with back window), `bz_san` (the 2026-11-13 back zone), `bz_pn` (bedroom only, WC elsewhere).
- **User chose PA7** (2026-11-28): U crosswise stair with 5 winders against the right wall, **flights 1.1 m wide** (`UW(4000, 1880, 1100)` / `pa7.html` `ST_W = 1.1`; the winder square is as wide as a flight). **Stair moved 0.6 m toward the front** (user, 2026-11-28): flight 1 x 1.88→3.70 at y 4.0–5.1, winders x 3.70–4.80, flight 2 back to x 1.88 at y 5.2–6.3, 100 open gap between the flights. The front rooms lost 0.6 m; the space freed behind went to the bedrooms ("chia đều cho các phòng ngủ"): Trệt PN1 +0.6 (only bedroom on that floor; kitchen keeps 4.6 × 3.7 and just moves forward), Lầu 1 middle room +0.3 and PN3 +0.3. The whole tum (front wall, phòng thờ, laundry, back wall: covered part y 0.4–8.65) moved forward with the stair so phòng thờ keeps 15.2 m²; the sân phơi gained 0.6 m. Areas now: khách 17.5, bếp + ăn 17.0, PN1 14.7, WC trệt 2.6 · PN2 17.0, phòng đọc 12.25, WC 4.9, PN3 11.55 · phòng thờ 15.2, khu giặt 9.4, sân phơi 28.3. Trệt: khách | stair, WC 1.7 × 1.5 under flight 2 (door from the 1.7 m left passage, kept clear: no shoe shelf, floor lamp in the front corner) | bếp + ăn | PN1 (left) with back window + right corridor to the exit door. Lầu 1: PN2 + balcony | stair hall | reading room | WC 3.5 × 1.4 | PN3. Tum: front terrace | phòng thờ (altar against the back wall, facing the street) | hall + open laundry (right wall), open to the stair well behind a rail | sân phơi with polycarbonate cover; door to sân phơi x 2.7–3.5.
- **Balcony 1.6 m deep** (user, 2026-11-28: +0.4 m, "nếu cần thì xây thêm trụ"): `BAL = 1.6` in `pa7.html` and `BAL = 1600` in `cad/ngang_options.py` (PA7 only; other options keep the 1.2 m `balcony`). The tum front terrace above (its roof) projects the same 1.6 m. Two 220 × 300 columns at the outer corners (x 0–0.22 and 4.78–5.0, y −1.6…−1.3) stand in the front yard and run up to the tum slab; they are visible plastered columns, not part of the hidden `frame` toggle. Edge beam at the balcony edge, side beams from −1.6. 2D: `deck()` site draws the 1.6 m balcony / terrace with the columns (option key `sites`).
- **Trệt PN1 on the left, corridor + exit door on the right** (user, 2026-11-28: "dời phòng ngủ tầng trệt qua bên trái" so air from the exit door crosses the kitchen diagonally): PN1 x 0.2–3.7 × y 10.6–14.8 (14.7 m²), bed head on the left party wall, wardrobe against the corridor partition (x 3.7), window x 0.6–3.3 on the back facade; corridor x 3.8–4.8 runs from the kitchen to the exit door x 3.9–4.7, door into PN1 at y 10.7–11.5. The fridge moved from the end of the right kitchen run to the left end of the back counter (fridge x 0.2–0.8, counter x 0.9–3.3 against the PN1 front wall), so nothing stands between the corridor and the kitchen. Code: `bz_pn(..., right=True)` in `cad/ngang_options.py` (PA9 keeps the left corridor); `bedroomSet(..., {left: true})` and `wardrobe(..., face = -1)` in `pa7.html` mirror the bedroom set.
- **Lầu 1: PN2 at the front, reading room in the middle** (user, 2026-11-28: swap them so the reading room gets more light from the stair). PN2 x 0.2–4.8 × y 0.2–3.9 (17.0 m²) keeps the front window + glass door to the balcony; bed head on the left party wall (`bedroomSet(lv, 1.5, xr, 1.6, 2.8, {left: true})`), wardrobe on the right wall; its door from the stair hall moved to x 0.95–1.75. Reading room x 1.3–4.8 × y 6.4–9.9 (12.25 m²): the wall facing the stair well (y 6.3–6.4) is **full-height glass** (floor to ceiling, black frame, 2D opening `GLASS` "VK") so skylight falling down the stair well reaches it, and the room still closes for air-conditioning; desk on the right wall, low bookshelf (1.8 m, keeps the WC's high window clear) on the WC wall, small sofa against the corridor partition. It has no outside window.
- **Stair = RC, open** (user, 2026-11-28: "cầu thang bê tông, không dựa tường 2 bên; bỏ tường quanh thang, nhất là phía bếp cho thoáng; các phòng phải kín để bật điều hoà"):
  - `stairs(g, y0, H, {front, back, inner1})` in `pa7.html`: each flight is a sloped RC waist slab (120) with steps on top, extruded from its side profile; flight 1 starts on the floor, flight 2 bears on the hole-edge beam; the 5 winders are one RC block on the right party wall. No spine wall: metal balustrades on the inner edges, plus `front` (living side) and `back` (kitchen side) on Trệt; `inner1: false` = wall handrail only (Trệt, where the WC wall is). It returns `f2Under(x)`, the flight-2 soffit height.
  - Removed walls: the spine wall on every floor, the full-height wall between the winders and the kitchen, the wall above the WC guarding flight 2 (now a balustrade), the tum wall behind the stair hole (now a glass rail). The cabinet under the winders is gone so air passes from the living room to the kitchen under the stair.
  - Kept closed for air-conditioning: PN1, PN2, PN3, reading room and phòng thờ now have **door leaves** (`kind: 'door'`); the 2026-11-13 "no door leaves" rule does not apply to `pa7.html`. The Trệt living + kitchen stay open to the Lầu 1 hall through the stair hole.
- **PA7 3D lives in `pa7.html`**, a copy of `index.html` whose model blocks (KÍCH THƯỚC, `stairs()`, `bathroom()`, TRỆT, LẦU 1, TUM, MÁI, KẾT CẤU, footprint) were rewritten for PA7; `backBedroom` and the old grid constants are gone.
  - Model coordinates = 2D plan / 1000. Everything is built inside the group `world` (`scale.x = -1`, `position.x = W`) so that, seen from the street, plan-left is on the left (the old `index.html` shows the mirror image). Labels, sky spot lights and lamps live in `world` too; `lroot` stops at `world`.
  - World ↔ model x: `toWorldX(x) = W - x`. Used by `WALK_START`, `whereAmI` (zones are in model x) and the sun (`sunDir(p)` is negated in x before placing the sun). New code that reads world positions must convert.
  - Trệt WC under flight 2: `vwall()` (vertical wall from an [x, y] polygon) builds its front wall in the flight gap up to the flight-2 soffit; the left/right walls also stop at the soffit; the part behind the stair (`Z_ST1` → `zw = Z_ST1 + 0.4`) is only 2.3 m high with its own ceiling and a triangular closure up to the soffit, so the kitchen sees over it to the stair.
  - Frame axes: z 0 · 2.0 · 4.0 (stair front) · 6.3 (stair back) · 10.5 · 15 (+ tum front/back walls). Water tank above the laundry, not above the altar.
  - **No plant pots** (user, 2026-11-28: they blocked the walkways): every `plant()` call, the `plant()` helper, the balcony planter box and the unused `M.plant/pot/potGray/trunk` materials were removed from `pa7.html`. Don't add plants back unless asked.
  - Checked in headless Chromium through a throwaway copy with `window.__dbg`: no console errors, room areas match the 2D sheet, walk mode climbs trệt → lầu 1 → tum, exits through the back door, sun and night modes run.
- **Next:** user feedback on `pa7.html` / PA7 Tum.

### Layout rules (user, 2026-11-13) — apply to every floor and every new option
- **WC oriented crosswise** ("quay ngang"): long side along the house width (x), short side along the depth (y). Never draw a WC whose long side runs front-to-back.
- **Stair runs along the length** (flights parallel to y) on the **right side** of the house, against the right party wall (x up to 4800). No crosswise stairs, no left-side stairs. *(Superseded 2026-11-28 by the crosswise stair round above.)*
- **Corridor width front-to-back = stair width.** The corridor beside the stair keeps that width all the way through the house.
- Everything drawn before these rules is superseded: Lầu 1 PA1–PA5 still have the stair on the left or crosswise. Trệt has been redrawn under the rules (2026-11-13); `index.html` got the new stair the same day (see 3D below).
- How the rules are drawn (Trệt): right band x 3800–4800 (clear 1000) = stair + corridor, corridor partition axis x 3750; rooms in the left band x 200–3700 (3.5 m). The stair sits inside the corridor band and blocks it, so the stair end that faces the house interior must border an open common room (khách/ăn) that runs ≥ 900 past the stair end; otherwise nobody can get from the left band into the corridor. Enclosed rooms beside a stair need their door before the stair foot.
- **Stair shape** (user, 2026-11-13, given for the 3D; same for every floor): from the floor, 4 risers crosswise → 1 diagonal winder in the corner → 11 risers lengthwise → 1 diagonal winder → 4 risers crosswise → next floor. 21 risers (trệt 3.6 m → 171 mm, lầu 3.4 m → 162 mm), going 260, flight width 1.0 m (user's choice). The long flight is against the right wall and both short flights point into the house, so the stair is 1.78 × 4.6 m (x 3020–4800). Each corner square is split along its diagonal: the first half is the tread of riser 4 (16), the second half is the diagonal step.
- **Stair position** (user, 2026-11-13): stair at y 5650–10250 (`Z_ST1 = Z_MID1 - 0.05 - 1.0 - 0.1`). On Tum the 1 m passage behind the stair to the sân phơi remains; on Trệt and Lầu 1 the back bedroom now sits right behind the stair (see Back zone).
- **No separate lightwell** (user, 2026-11-13): the left lightwell (x 0.2–1.2) was removed from every floor and from the roof. The only lightwell is the glass skylight over the stair hole.
- **Back zone, Trệt + Lầu 1** (user, 2026-11-13, latest; replaces the "WC dọc" exception), built by `backBedroom(lv, name, blanket, exit)`:
  - The back bedroom is on the stair side, pushed right against the stair's back wall: x 1.3–4.8, y 10.35–13.7, 11.7 m². That wall gets high glass strips. The bedroom has no direct window.
  - On the other side, a 1 m corridor along the left wall (x 0.2–1.2, = stair width) runs to the back. The bedroom door x 1.2–1.3 opens off it.
  - The last 1 m before the back facade (y 13.8–14.8, behind `Z_BK`) holds a **crosswise WC** behind the bedroom (x 2.3–4.8, 2.5 × 1.0 m: lavabo – shower with high window – WC against the right wall). The WCs are stacked.
  - Left of the WC (x 0.2–2.2): on Trệt, a **sân rửa chân** (wet tile, tap, floor drain) with an **emergency exit door** x 0.4–1.2 in the back facade. On Lầu 1 it is the end of the corridor, with back windows.
  - On Trệt the kitchen ends 1 m before the bedroom wall so the back corridor can be entered. The dining table blocks the stair-side corridor x 2.02–3.02 (user's choice), so the way back is through the aisle between kitchen and dining chairs.

### Current status
- **Next:** user feedback on the new Trệt PA1–PA7, then redraw Lầu 1 under the layout rules (stair hole must match the chosen Trệt stair), then Tum. No Lầu 2.
- **Lầu 1:** PA1–PA5 drawn (`cad/out/`) before the layout rules. PA6 (2026-11-27) is the first Lầu 1 option under the rules. Waiting for user feedback; the user has not chosen yet.
  - PA1 (like 3D): front bedroom + balcony | U-stair + WC (1.2 m wide) in the middle | reading room beside the lightwell | back bedroom
  - PA2: reading room at the front + balcony; bedrooms in the middle (lit only via the lightwell) and at the back
  - PA3: U-stair rotated across the width (2.2 m deep), square WC 2.0×2.25, larger reading room
  - PA4: big lightwell between stair, corridor and reading room; WC at the back facade with a window; small back bedroom
  - PA5: open reading room (library) off the corridor; back bedroom with a rear loggia
  - PA2, PA3 and PA4 move the stair or WC, so choosing one affects all other floors.
  - PA6 (user, 2026-11-27: "phòng đọc bao quanh cầu thang"): same stair/back zone as 3D, but PN2 moves to the front (window + glass door to the balcony, 14.7 m²) and the reading room is an open L around the stair (front band y 3.5–5.65 full width + left band x 0.2–2.02 beside the corridor), lit by the stair skylight. The winder stair is hand-drawn by `winder_stair()` (`arch_stair` has no winders); `draw()` takes `lines` (open polylines) and each option may set `area_note`.
  - **PA6 3D lives in `pa6.html`**, a full copy of `index.html`. It differs only in: the title and `.sub`; the LẦU 1 block (`zr = 3.45`, `stairs(…, true)` adds the rail facing the reading room); and the **widened light well** (user, 2026-11-27), which touches `TUM_VOID`/`WELL_HOLE` in KÍCH THƯỚC, the TUM slab, rails, floors and laundry basket, the MÁI hole/skylight/water tank (moved to x 0.25–1.85), `holeBeam(g, y, x)` in KẾT CẤU and the `skyLight` position in NẮNG THẬT.
    - Widened light well: the tum slab hole and the roof skylight cover the stair plus the 1 m corridor beside it (`WELL_HOLE` x 2.02–4.8, z 5.65–10.25). On Tum that corridor strip is **left open** (`TUM_VOID`, z 5.65–9.25; user rejected a glass floor) with glass rails along its left edge and in front of the stair-arrival landing (the last 1 m stays concrete). Tum circulation from the landing to the phòng thờ goes through the khu giặt (≈ 1.1 m clear between the sink counter and the rail; the basket sits against the left wall).
    - Measured with the same raycast method (CIE overcast daylight factor at 0.75 m, no reflections), before → after: reading room front band 0.8 → 2.1 %, left band 0.04 → 2.3 %, corridor 1.8 → 7.1 %, tum laundry 2.2 → 8.9 %. (A glass floor instead of the void gave 1.6 / 1.3 / 4.7 %.)
    - Every other change (Trệt, UI, other shared code) must be made in both files. It shares the `localStorage` keys with `index.html`.
- **Trệt:** PA1–PA7 redrawn under the layout rules (`cad/out/tret/`, 2026-11-13). Waiting for user feedback. Old PA1–PA10 are gone (PA8–PA10 outputs deleted).
  - Every option has the 5 m front yard: car on the left, kids' play area on the right, sliding gate.
  - Default stair = `stair2(y0)`: 2 straight flights in line (10 + 10 risers × 180, landing 1.0 m), 1000 wide, 5680 long, rising toward the back.
  - PA1: stair at the front | khách + ăn + bếp open on the left | lightwell 3.5×1.2 | WC ngang 3.5×1.45 | PN1 full width at the corridor end (`back_block()`)
  - PA2: PA1 front; PN1 suite full width with en-suite WC ngang 2.5×1.45 at the back facade (only WC on Trệt); KHO under flight 2
  - PA3: PA1 with a 1.2 m covered porch (facade axis y 1300); PN1 4.6×2.7
  - PA4: stair at the back (y 9100–14780); PN1 at the front facade, entry through the corridor; WC ngang + lightwell; khách + ăn + bếp at the back beside the stair
  - PA5: U-stair along the length (2 flights × 1000 side by side, x 2800–4800, y 4300–7640); khách full width at the front
  - PA6: PA1 with kitchen/dining at the front (sink window to the yard) and living in the middle
  - PA7: single 20-riser flight (4940, no landing, > 18 risers) + KHO under it; kitchen island
- **3D (`index.html`):** levels Trệt (y 0) · Lầu 1 (y 3.6) · Tum (y 7.0, `levels[2]`), roof at `ROOF_Y` 10.0. Lầu 2 was removed on 2026-11-13. The core is built around the new stair (`stairs()` + `prism()` for the winders, grid constants `ST_W/ST_G/X_LF/X_ST/X_COR/Z_ST0/Z_ST1/Z_HALL/X_WC`). The front rooms' back wall is `Z_HALL = Z_ST0 - 0.05` = the front edge of the stair hole, so there is no gap in front of the stair.
  - Trệt: khách y 0.2–5.65 (25 m²) is open to bếp + ăn.
    - The sofa/TV/rug set is centred between the door and the stair (sofa y 1.7–4.1).
    - A tủ chén sits under the long flight of the stair (x 4.25–4.8, where the underside is > 1 m). The dining table runs along the length right beside it (x 2.4–3.2, y `Z_ST0`+1.3…+2.9), with 2 chairs inside the stair well.
    - Opposite, the kitchen runs along the left wall: fridge, then counter + upper cabinets ending at y 9.35, 1 m before the bedroom wall (the entry to the back corridor).
    - Behind the stair: PN1 + back corridor + WC ngang + sân rửa chân + exit door (Back zone above).
  - Lầu 1 (user, 2026-11-13), from the front:
    - **Phòng đọc sách** is full width (y 0.2–2.1, 8.7 m²) facing the balcony. The facade has a window x 0.35–3.25 (sill 0.75) above a 2.9 m desk with 3 chairs looking out, plus a glass door x 3.45–4.5 to the balcony.
    - Then **PN2** x 1.3–4.8, y 2.2–5.55 (11.7 m²; user asked for a bigger PN2 and a smaller reading room: the dividing wall axis is `zr = 2.15` in the Lầu 1 block). It has no window; it gets light through high glass strips (y 1.9–2.5 m) in its front wall (from the reading room) and in its back wall (from the stair skylight). Its door x 1.2–1.3 opens off a 1 m passage along the left wall (x 0.2–1.2) that links the reading room to the middle.
    - Then the stair. Left of the corridor x 2.02–3.02 is "Sinh hoạt · tủ sách" (x 0.2–2.02, y 5.65–10.35). User, 2026-11-13: no sofa or coffee table. Only a 1.5 m bookshelf against the left wall, centred in the zone (`zm`), with the floor lamp beside its front end.
    - Behind the stair: PN3 + back corridor + WC ngang (Back zone above, stacked over Trệt). The zone behind the bookshelf is left clear for the way into the back corridor.
  - Tum:
    - Phòng thờ y 1.2–5.55 (20 m²); its back wall is the stair hole's front edge, and its door x 0.35–1.15 (left of the altar) opens into the hall left of the stair.
    - **Khu giặt** x 0.2–2.02, y 7.0–10.35, **open with no walls** (user, 2026-11-13): washer + dryer stack, sink counter, upper cabinets, basket. It opens onto the tum hall and the passage behind the stair, which leads to the sân phơi door x 3.9–4.7.
  - Upper slabs have `STAIR_HOLE` only. A rail runs on the corridor side of the hole (Lầu 1: the well part; Tum: from the hole's front edge); the front edge is the front rooms' wall, and a wall runs behind the stair on every floor.
  - **Skylight above the stair** (user, 2026-11-13): the roof slab has `STAIR_HOLE`, and `skylight()` in MÁI covers it with glass and a metal frame, so the stair hole is the house's light shaft. The water tank is at x 0.6–2.4, y 5.6–6.4 on the roof.
  - **RC frame** (user, 2026-11-13; section `KẾT CẤU BTCT`, material `M.rc`):
    - Columns 220×300 sit in both party walls (1 cm proud) on 5 axes: facade, y 3.0, front and back edges of the stair hole, back facade. They run trệt → lầu 1. On Tum the 3 middle axes plus the tum front-wall corners (y 1.1, standing on a beam) run up to the roof; the back-facade columns stop inside the sân phơi parapet.
    - Under the Lầu 1 and Tum slabs: crosswise beams 220×400 on every axis, side beams 200×350 along both party walls (cantilevered to the balcony edge, with an edge beam at y -1.2), and an edge beam along the left edge of the stair hole. Tum adds beams under the tum front wall (y 1.1) and the sân phơi wall (y 11.4). The roof has the same set over y 1.0–11.45.
    - Each column segment belongs to the `s` group of the floor it stands on, and each beam to the slab above it, so the per-level views stay right. Beams stand 1 cm proud of coincident wall faces to avoid z-fighting.
    - Toggle **"Cột, dầm BTCT"** (`#tFrame` ↔ `state.frame`, **default unticked/hidden**, user 2026-11-13): every column/beam mesh is collected in `frame` and shown/hidden in `applyState`. New structural members must go through `rc()` in KẾT CẤU BTCT so the toggle covers them.
  - **No door leaves on rooms** (user, 2026-11-13): bedroom and phòng thờ openings are `kind: 'open'`. Door leaves remain only on the WCs, the back emergency exit and the sân phơi door.
  - Visual features: procedural textures, dark edge outlines, the section toggle, walk mode.
  - **Modern / youthful look** (user, 2026-11-13):
    - Palette in `M`: warm-white walls; accent paint panels (`paintSage/Terra/Blue/Blush`) behind beds, in the reading room and as the navy TV wall; light oak floors and furniture; 800×800 light tiles; terrazzo stair; mint WC tiles; subway-tile backsplash/shower; white lacquer + sage/navy cabinets; quartz tops; matte black metal; brass accents.
    - Patterned textures: `lattice()` rugs, `painting()` abstract art.
  - **Decor helpers** (section `Trang trí, đèn`):
    - Furniture and finishes: `plant(kind 'bush'|'tall'|'snake', pot)`, `art`, `panel` (accent paint/tiles 2 mm off a wall, in `s`), `rug`, `curtain`, `wardrobe`, `bedroomSet` (shared by PN1/PN2/PN3).
    - Small objects: `vase`, `bookStack`, `plates`, `fruitBowl`.
    - Lights: `pendant`, `ceilingLight`, `tableLamp`, `floorLamp`.
    - `chair(…, seat)`, `bed(…, headM, throwM)` and `sofa(…, m)` were rebuilt with legs, cushions, pillows and throws.
    - Rooms are fully furnished: living (curtains, mirror, rug, sofa + pillows, round coffee table, slatted TV wall, art, plants), dining (plates, fruit, 2 pendants), full kitchen (fridge, sink + tap, cooktop + pot + kettle, hood, board, knife block, LED strip), reading room (desk items, wall shelves, roller blind), bedrooms, WC (vanity, vessel basin, round LED mirror, towel), altar extras, laundry, terrace bistro set, outdoor lights.
  - **Stair rail**: `stairs(g, y0, H, front)` with `front = true` (Trệt only) adds the outer rail on the first flight facing the living room (bars every 11 cm plus a sloped handrail to the right wall). It also adds LED step lights on the long-flight wall.
  - **Day / night** (`#timeBtns`, `state.night`, persisted):
    - `applyTime()`, called from `applyState`, switches sky/fog colour, hemisphere/sun (moon) intensity and colour, env intensity and exposure (`TIME` presets).
    - It also toggles `lamps` (PointLights made by `lampAt`, no shadows, attached to the floor's root via `lroot`) and the emissive `glows` materials (`M.bulb/shade/led/altarLamp`).
    - **Performance rule:** lamps are `visible = false` by day, and only about 12 real PointLights exist (living ceiling + floor lamp, dining pendant, stair ×2, 3 bedroom ceilings, reading, sinh hoạt floor lamp, phòng thờ, laundry, entrance). Every other fixture is glow-only (`light = 0`). Before adding another `lampAt`, consider glow-only.
  - Display toggles (user, 2026-11-13): defaults are "Bỏ 2 tường bên" + "Nội thất" ticked; "Nhà hàng xóm 2 bên", "Tên phòng" and "Cột, dầm BTCT" unticked.
    - The user's choices persist in `localStorage['nha-ong-5x15:hien-thi']`, a JSON object of the 6 toggle booleans (incl. `sun`) plus `night` (`SAVED_KEYS`).
    - The `TOGGLES` map (checkbox id → `state` key) drives loading, the `onchange` bindings, the checkbox sync and saving in `applyState`.
    - Saving is skipped while walking, because walk mode temporarily forces `section` off.
    - To add a display toggle: add the checkbox, a `state` default and a `TOGGLES` entry.
  - **Sun study** ("Nắng thật theo giờ", `#tSun` ↔ `state.sun`, section `NẮNG THẬT`, in both `index.html` and `pa6.html`; user, 2026-11-27):
    - Site facts from the user: **Đà Nẵng, façade (z < 0) faces Southeast**, both neighbours as tall as the house (`neighborL/R` now 10.4 m), a wall as tall as the house 2 m behind the back facade (`backWall`, shown only in sun mode), open in front.
    - `sunPos()` = NOAA formula, UTC+7, the 21st of the chosen month; `sunDir()` maps compass → model with +x = the right-hand side seen from the street (as in the 2D plans). Note: the 3D geometry is a mirror image of the 2D plans (from the street the stair appears on the left in 3D); the mapping keeps shadows correct relative to the plans.
    - Hidden parts (upper levels, roof, section walls, neighbours, back wall) still cast shadows: `ghostHidden()` makes them visible with the `GHOST` material (no colour/depth writes, shadow map only). `buildSurfaces` skips ghosted meshes (`userData.mat`).
    - `applySunLight()` drives the sun (shadow map 4096, frustum ±15 while on), a weaker hemisphere/env fill, and two shadow-casting `SpotLight`s that roughly stand in for diffuse sky: `skyLight` under the stair skylight and `frontSky` in front of the façade. No inter-reflection.
    - UI: hour slider 5:00–18:30, month select, city, façade direction, "▶ Cả ngày" animation (1 h/s). Params persist in `localStorage['nha-ong-5x15:nang']`. Pressing Ban ngày/Ban đêm turns sun mode off.
    - Daylight analysis done for PA6 (2026-11-27, throwaway raycast script, CIE overcast daylight factor at 0.75 m, glass τ 0.7, no reflections): reading room front band 0.8 %, left band 0.04 %, corridor 1.8 %; widening the tum slab hole + skylight over the 1 m corridor beside the stair (x 2.02–3.02, z 5.65–9.25) → 1.8 % / 2.1 % / 6.2 % (glass floor instead of a void: 1.6 % / 1.6 %); open/glass treads change < 0.2 %. Direct sun on the reading room is ≈ 0 h all year; back rooms get no direct sun (back wall).
  - **Mobile** (user, 2026-11-13):
    - `TOUCH = matchMedia('(pointer: coarse)')` adds `body.touch` and caps the pixel ratio at 1.5.
    - Screens ≤ 760 px start with both panels collapsed; `#uiMin` collapses `#ui`, and `#info` sits bottom-right.
    - Safe-area insets are respected. The viewport meta blocks page zoom.
    - Orbit gestures come from OrbitControls: 1 finger rotates (or pans via `#dragBtns`), 2 fingers pinch-zoom and pan.
    - Walk mode on touch:
      - `#walkJoy` virtual joystick, bottom-left; `walk.joy` gives direction and push strength, full push = run.
      - 1-finger drag looks around; 2-finger pinch changes FOV; double-tap a floor teleports. All of this is in the `pointers` map handlers.
      - The keyboard pad and `#ui` are hidden; `#walkHud` moves top-right.
    - `.kb` / `.tc` hint lines switch between keyboard and touch help.
    - `#fsBtn` "Toàn màn hình" uses the Fullscreen API (+ `webkit` prefix). iPhone Safari has no element fullscreen, so the button explains "Thêm vào MH chính" instead (apple-mobile-web-app meta tags are set).
    - Tested with Chromium iPhone 13 emulation by dispatching synthetic PointerEvents: joystick, look drag, pinch and double-tap all worked.
  - **LAN hosting for phone tests:** serve only the page, never the repo (it contains `.git`): `ln -sf "$PWD/index.html" /tmp/nha-ong-web/index.html` then `/usr/bin/python3 -m http.server 8080 --bind 0.0.0.0 --directory /tmp/nha-ong-web`. Open `http://<ipconfig getifaddr en0>:8080/`. The macOS firewall (stealth mode) blocks Homebrew `python3`; the Apple-signed `/usr/bin/python3` is allowed automatically. The phone needs internet for the three.js CDN.
  - Browser testing: in omp's hidden headless browsers (WebKit and Chromium) `requestAnimationFrame` never fires, so the page's loop stops after ~34 frames and `tab.screenshot()` times out. A `headed: true` WebKit window works only while it is really on screen. Otherwise drive state and checks through a throwaway copy that exposes `window.__dbg`, calling `renderer.render` / `walkStep` manually.

## Architecture & Data Flow

### 2D pipeline (`cad/`)
```
OPTIONS["PA<n>"] (spec dict, data only)
  → main(ids)  — one MCP session (mcp_call.session) per run
  → plan_common.draw(call, opt, intent, level, stair, area_note, site)
       drawing_new → arch_plan_from_spec (walls/openings/rooms) → arch_stair → arch_catalogue_insert
       → voids/labels/notes (entity_create_*) → arch_dimension_chains (left + top) → site() callback
  → drawing_save_as  cad/out[/tret]/<id>.dxf
  → render_png (ezdxf + matplotlib Agg, white bg / black lines)  <id>.png
  → contact_sheet (only when len(ids) > 1)  lau1_so_sanh.png / tret_so_sanh.png
```
- Each script starts **its own** stdio MCP server, using the command and env from `.omp/mcp.json`. Scripts don't depend on the agent's MCP session and run from any cwd (`ROOT` comes from `__file__`).
- `session()` yields `(client, call)`. `call(tool, **args)` routes through the server's `call_tool` proxy with `raise_on_error=False`, then unwraps a lone `{"result": …}`.
- Room areas are **measured** by `arch_plan_from_spec`, never typed. The script prints them and adds them to the notes.

### 3D (`index.html`)
- One `<script type="module">`. An importmap loads `three@0.170.0` (core + `examples/jsm` addons: OrbitControls, CSS2DRenderer, RoomEnvironment) from jsdelivr. There is no build step.
- Script sections, marked by `// ================== NAME ==================` banners, in this order:
  1. KÍCH THƯỚC (dimensions)
  2. RENDERER
  3. TEXTURE
  4. VẬT LIỆU (materials)
  5. HÀM DỰNG HÌNH (geometry helpers)
  6. NHÓM ĐỐI TƯỢNG (object groups)
  7. TẦNG TRỆT
  8. LẦU 1
  9. TUM
  10. MÁI (roof)
  11. SÂN TRƯỚC (front yard)
  12. BẢNG DIỆN TÍCH (area table)
  13. TƯƠNG TÁC (interaction)
  14. ĐI TRONG NHÀ (walk mode)

  The init block (camera, `applyState()`, `setAnimationLoop`) comes last.
- Each level is a group: `levels[i] = {name, y, h, root, s (structure), f (furniture, userData.jitter), wh, rooms}`.
- Global registries:
  - `sectionHidden`: meshes hidden by "Bỏ 2 tường bên"
  - `labels {obj, level, kind: 'room'|'tag'}`
  - `zones {level, name, x0..z1}`: room names shown in the walk HUD
  - `surfaces`: walkable meshes
- UI state lives in `state = {level, section, neighbors, labels, furniture}`. All visibility goes through `applyState()`. Camera moves go through `flyTo([pos, target])`, which sets a tween that the render loop eases.

## Key Directories
- `cad/`: 2D generators and helpers (Python).
- `cad/out/`: Lầu 1 outputs (`PA*.dxf|png`, `lau1_so_sanh.png`). **Committed**: generated files are tracked.
- `cad/out/tret/`: Trệt outputs (`PA1–PA7`, `tret_so_sanh.png`, a 4-column grid).
- `cad/out/ngang/`: crosswise-stair round (PA1–PA10, Trệt + Lầu 1 each, `ngang_so_sanh.png` 5-column grid).
- `.omp/`: `mcp.json`, the AutoCAD MCP server config.
- `removed-dont-care/`: archived experiments (Planner5D fetch/convert, a furniture_tool web app). Ignore it. It is not in `.gitignore`, so it shows as untracked.

## Development Commands
```bash
PY=~/.local/pipx/venvs/autocad-mcp-pro/bin/python      # the only interpreter with fastmcp/ezdxf

$PY cad/floor1_options.py            # all Lầu 1 options + rebuild lau1_so_sanh.png
$PY cad/floor1_options.py PA3        # one option (comparison sheet NOT rebuilt → may be stale)
$PY cad/tret_options.py PA1 PA7      # subset ≥2 → sheet OVERWRITTEN with only these options
$PY cad/tret_options.py              # all Trệt options + tret_so_sanh.png
$PY cad/ngang_options.py             # crosswise stair PA1–PA10 (Trệt + Lầu 1) + ngang_so_sanh.png

$PY cad/mcp_call.py search_tools '{"query":"stair"}'      # explore MCP tools
$PY cad/mcp_call.py describe_tool '{"name":"arch_stair"}'
$PY cad/mcp_call.py <tool> '<json args>'                    # any tool; JSON output cut at 60k chars

open index.html                       # 3D; needs internet for the CDN
```
- No build, lint, or package-install step exists.
- Option ids are not validated up front. A typo raises `KeyError` mid-run, after earlier options are already saved.

## Code Conventions & Common Patterns

### General
- Units: **2D in mm, 3D in metres**. Origin is the front-left outer corner. x runs across the width (0→5000), y runs into the depth (0→15000). y < 0 is the balcony/street; on Trệt the yard runs to y = −5000.
- 3D mapping: `x3d = x/1000`, `z3d = y/1000`, `y3d` = height.
- Generated outputs are named by option id: `PA<n>.dxf|png`.
- Room names are uppercase Vietnamese: `PHÒNG NGỦ 2`, `P. ĐỌC SÁCH`, `P. KHÁCH`, `BẾP + ĂN`, `G.TRỜI` (narrow lightwell). Room labels are anchored at their top-left.

### 2D option spec (`OPTIONS["PA<n>"]`)
- Keys: `title, idea, pros, cons, walls, openings, stairs, rooms, voids, furniture[, labels, outlines]`. `outlines`: closed polygons (stair landings).
  - `stairs`: `[((x, y), dir_deg, "right"|"left"[, override])]`. The script's `STAIR` dict is merged with the optional override, e.g. `{"kind": "straight", "width": 1000}`.
  - `rooms`: `[(name, (x, y))]`. Ids become `R1…` and numbers `"{level}.{k:02d}"`; `arch_plan_from_spec` requires a non-empty `number`.
  - `furniture`: `[(catalogue_name, x, y, rot)]`. Rotation: 0 = back on a bottom wall, 180 = top wall, −90 = left wall, 90 = right wall. Names in use: `double_bed, nightstand, wardrobe, shower_tray, wc, wall_basin, desk, armchair, bookshelf, sofa_3_seat, coffee_table, kitchen_counter, fridge, dining_table_4`.
  - `voids`: `[(x0, y0, x1, y1)]`, drawn as a HIDDEN-linetype cross.
  - `labels`: `[(text, (x, y))]`.
- Walls: build them with `Walls().add(id, a, b).op(wall_id, u0, u1, tag, kind)`.
  - Calls chain. Walls are 100 mm `aac` partitions, horizontal or vertical only.
  - Add each wall from its smaller to its larger coordinate.
  - `op()` takes **absolute** x or y along the wall.
- Exterior openings: `front(x0, x1, tag, KIND)` and `back(...)`. They compute offsets on the `EXT` ring (axis inset 100, wall 200). Side walls are party walls, so there is no side-wall helper.
- Opening kinds:

  | Kind | Sill (mm) | Height (mm) |
  |---|---|---|
  | `DOOR` | – | – |
  | `GLASS_DOOR` | 0 | 2700 |
  | `WINDOW` | 900 | 1400 |
  | `HIGH_WINDOW` | 1600 | 600 |
  | `GLASS` | 0 | 3200 |

- Every wall and opening id/tag must be unique within an option (`D1`, `K1`, `C1`, `S1`…).
- Reuse the presets in `tret_options.py` (`stair2()`, `back_block()`/`back_rooms()`, `living()`, `kitchen()`, `wc_row()`, `bedroom()`, `SHOPFRONT`) and the `bedroom()` helper in `floor1_options.py`. Don't copy their coordinates.
- One room label per closed face (`arch_plan_from_spec` refuses a second `at` in an already-labelled face); name merged spaces once (e.g. `KHÁCH + ĂN + BẾP`) and add zone names via `labels`. A room label's name line sits slightly above its anchor: keep anchors ≥ 250 below a wall.
- `site` callback draws outside the house: `balcony` (Lầu 1), `yard` (Trệt; also uses `entity_create_circle`).
- Stair dimensions:

  | Floor | Risers | Riser height (mm) | Going (mm) | Flight width (mm) |
  |---|---|---|---|---|
  | Lầu | 20 | 170 | 260 | 1100 |
  | Trệt | 20 | 180 | 260 | 1000 (straight / `stair2`, U in PA5) |

  Measured footprints:
  - U from (750, y0), dir 90, right → x 200–2400, y0…y0+3440
  - U from (3640, 4600), dir 180, right → x 200–3640, y 4050–6250
  - straight, 1000 wide → 4940 long; `stair2(y0)` (2 × 10 risers + 1000 landing) → y0…y0+5680, x 3800–4800
  - U from (4300, y0), dir 90, left, width 1000 → x 2800–4800, y0…y0+3340
- Error handling: `plan_common.checked(call, tool, **args)` raises `RuntimeError("<tool>: <message>")` when a result dict has `ok: False`.
  - Use it for every MCP call whose failure matters.
  - Plain-text error results slip past it.
  - Nothing is caught, so one failure stops the run.

### 2D gotchas
- MCP `view_screenshot` and `drawing_export_pdf` render only on a dark background. Always produce PNGs with `render_png`, which uses ezdxf `Configuration(background_policy=WHITE, color_policy=BLACK)`.
- The ezdxf renderer drops the `\P` after an auto-wrapped MTEXT line. That is why `draw()` wraps notes itself (62 chars) into one wide MTEXT.
- Areas are measured per closed face. Rooms without separating walls merge: the stair and corridor count into the living room. A `GLASS_DOOR` opening splits faces.
- `arch_dimension_chains` uses only the left and top sides; the bottom chain collides with the balcony.
- `arch_stair` with direction 180 draws "UP" upside down. This is cosmetic.

### 3D patterns (`index.html`)
- `box(g, x0, x1, y0, y1, z0, z1, m)` takes **absolute min/max**, not sizes.
- Walls:
  - `wall(g, axis, u0, u1, c0, c1, y, h, openings, m)`: `axis 'x'` runs along x at depth c, `'z'` runs along z.
  - Openings are `{from, to, bottom, top, kind: 'door'|'window'|'glassdoor'|'open', panels, swing}`.
  - Side walls must go through `sideWalls()` or into `sectionHidden`.
- `room(lv, name, x0, x1, z0, z1, m, {area, label, ly})` does four things:
  - adds the floor finish
  - adds a `zone` for the walk HUD
  - adds a CSS2D label, attached to `scene` and not to `lv.root`
  - adds an area entry, as a typed rectangle (unlike 2D, where areas are measured)
- Three seeded PRNGs:

  | PRNG | Seed | Used for |
  |---|---|---|
  | `rnd` | 7 | layout/décor |
  | `jrnd` | 3 | z-fight jitter only |
  | `trnd` | 11 | textures |

  - Add new `rnd()` calls only at the end of the existing call order; every call shifts later outputs (books, clothes).
  - Never use `jrnd` or `trnd` for layout.
- Z-fighting:
  - The renderer uses `logarithmicDepthBuffer`.
  - `box()` in a group with `userData.jitter` (`lv.f`) grows by a seeded 1–3 mm. `cyl`, `sphere` and `beam` do not.
  - Keep ≥7 mm between furniture faces, or nest one piece inside the other. In `bed()` the frame starts inside the headboard; floor décor sits at +25 mm.
- Textures: `canvasTex` factories (`plaster, tiles, bricks, planks, grain, dots, grass`) are UV-mapped with `worldUV` (UV in metres; `size` = metres per tile). `outline(mesh)` adds dark edges.
- Camera: OrbitControls with `zoomToCursor` and arrow-key pan. `#dragBtns` swaps left-drag/one-finger between rotate and pan.
- Walk mode (ĐI TRONG NHÀ):
  - Constants: `EYE 1.6`, `STEP 0.35`, `WALK 1.4`, `RUN 3.2`; FOV 70 while walking, 45 otherwise.
  - **Horizontal collision ON except doors** (user, 2026-11-13; it replaced the earlier "no collision" request). The walker is a cylinder `R 0.22`. `moveAxis()` moves x and z separately, casting horizontal rays at the `BODY` heights (0.37–1.7 m above the feet), 3 rays per height (centre ± 0.9R), against `surfaces` with `solid`. Non-solid meshes are tagged `userData.pass`: door leaves (`doorLeaf`), the glazing of `glassdoor` openings, and the yard gate leaf. Anything lower than 0.37 above the feet does not block (stair risers, tam cấp, rugs, pebbles) and is climbed by `settle()` (downward ray from feet + `STEP`). Door assist: if only one body edge is blocked and the centre is free, the walker slides sideways into the opening. A throwaway-script test confirmed walking trệt → lầu 1 → tum on the new stair and stopping at walls, rails and furniture.
  - New meshes that should be walk-through (doors, curtains…) need `userData.pass = true`; everything else blocks automatically.
  - `startWalk` saves `{level, section}` and forces `level: 'all', section: false`; `stopWalk` restores them.
  - The HUD `#walkHud` sits bottom-left (it must not cover the view) and collapses via ▾.

### 3D: things that must stay in sync
- Checkbox `checked` attributes (`#tSection`, `#tNeighbors`, `#tLabels`, `#tFurniture`) ↔ `state` defaults in TƯƠNG TÁC. `.on` classes on `#levelBtns` / `#dragBtns` ↔ the initial state.
- "Nhà hàng xóm" has no effect while `section` is on (`neighbors && !section`).
- Adding or removing a level touches all of these:
  - `LEVELS` and `ROOF_Y`
  - the per-level build blocks (`levels[i]`; TUM uses `levels[2]`, MÁI uses `LEVELS[2].y`)
  - the `#levelBtns` HTML (`data-level` = level index)
  - the `WALK_START` keys
  - `footprint[]` / `note[]` in BẢNG DIỆN TÍCH
  - the neighbour box heights (`neighborL/R`) and the 'all' camera in `focusY` / `VIEWS.persp` / `VIEWS.front`
  - the `.sub` subtitle and the `#info` heights
  - `applyState` derives the top level from `levels.length`.
- Walk HUD hint text ↔ `KEYS` and the pad controls.
- `stairs()` and `bathroom()` hard-code positions derived from the grid constants (`Z_ST0`, `X_ST`, `X_COR`…). Move them together with the constants.

## Important Files
- `cad/plan_common.py`: `EXT`, opening kinds, `front`/`back`, `Walls`, `checked`, `draw`, `render_png`, `contact_sheet`, `OUT`.
- `cad/floor1_options.py`: Lầu 1 `STAIR`, `bedroom()`, `balcony`, `OPTIONS`, `main(ids)`. The docstring still mentions Lầu 2 (stale).
- `cad/tret_options.py`: Trệt presets (`stair2`, `back_block`, …), `yard`, `OPTIONS` PA1–PA7, `main(ids)`, `OUT_T`.
- `cad/mcp_call.py`: `ROOT`, `CONFIG`, `session()`, CLI.
- `index.html`: the whole 3D app (HTML UI, CSS, module script). `pa6.html`: the same app with Lầu 1 = PA6. `pa7.html`: the app rebuilt for the chosen crosswise-stair PA7 (all floors, mirrored `world` group; see Crosswise stair round).
- `cad/ngang_options.py`: crosswise-stair round PA1–PA10 (stair builders, back-zone helpers, `OPTIONS`, PA7 tum, sheets).
- `.omp/mcp.json`: MCP server `autocad`.

## Runtime/Tooling Preferences
- Python **3.12 pipx venv** of `autocad-mcp-pro` 1.8.0 (https://github.com/U-C4N/Autocad-MCP), installed with `pipx --python python3.12 "autocad-mcp-pro[pdf]"`. It provides `fastmcp`, `ezdxf` 1.4.5, `matplotlib`, and Pillow.
  - System `python3` will not work.
  - There is no requirements file. Don't add dependencies without asking.
- MCP server `autocad` is configured in `.omp/mcp.json`:
  - command: `~/.local/bin/autocad-mcp`
  - `AUTOCAD_MCP_BACKEND=ezdxf`: headless; there is no AutoCAD on this Mac
  - `ALLOWED_PATHS`: this repo only
  - `TOOL_PACKS=core,arch`
  - `DISCOVERY_MODE=search`: use `search_tools`, `describe_tool`, `call_tool`
  - timeout: 120 s
  - The server says to batch calls and to use dry-run plus `expected_revision` for edits.
- MCP tools in use:
  - `drawing_new`
  - `arch_plan_from_spec`
  - `arch_stair` (kind `u` / `straight`)
  - `arch_catalogue_insert`
  - `entity_create_polyline` / `line` / `circle` / `text` / `mtext`
  - `arch_dimension_chains`
  - `drawing_save_as`
- 3D: plain browser and internet (jsdelivr CDN). No Node, bundler, or package manager.
- Git: a single commit on `main` (remote `origin` = `github.com:phamtanlong/house-3d-designer`).
  - `cad/plan_common.py`, `cad/tret_options.py` and `cad/out/tret/` are **untracked**. The working-tree `floor1_options.py` imports `plan_common`, so commit them together.
  - Don't commit unless asked.

## Testing & QA
There are no tests, linters, formatters, type checks, or CI. Verify by generating outputs and looking at them.
```bash
$PY -m py_compile cad/*.py                         # syntax
$PY cad/floor1_options.py PA1                      # regenerate; read printed areas / omitted / critique
$PY -m ezdxf audit cad/out/PA1.dxf                 # read-only DXF integrity ("No errors found.")
find cad/out -newer cad/plan_common.py             # outputs NOT listed predate the shared helpers
```
- Visual check: open `cad/out/<id>.png` and the `*_so_sanh.png` sheets. Confirm a white background, black lines, readable notes, and the layout rules (stair on the right along y, crosswise WC, corridor = stair width).
- After a one-option iteration, rerun the script with no args so the comparison sheet matches.
- Avoid the MCP `drawing_audit` tool for checks: it repairs and writes the file.
- 3D, only when asked: open `index.html` and check the DevTools console. Exercise the level buttons, the toggles, and walk mode.
