# 06 — Procedural Modeling Patterns

Reusable recipes for the operations that come up in almost every prop generator. Each is described in plain English + the node chain + the gotcha. Pseudocode-level Python is in `reusable_components/procedural_node_tree_recipes.md`; working builders are in `reusable_components/geometry_nodes_node_group_library.py`.

All node identifiers here are verified — see `references/node_reference_summary.md`.

---

## Pattern: parameterized board / box

**Goal:** a rectangular solid sized by Length × Width × Thickness.
**Chain:** `Combine XYZ (L,W,T)` → `Mesh Cube (Size)` → `Set Material` → out.
**Why Combine XYZ:** Mesh Cube's *Size* is a single Vector socket; build it from three floats so each dimension is independently exposed.
**Gotcha:** the node is `ShaderNodeCombineXYZ` (no `FunctionNodeCombineXYZ`). Mesh Cube is centred on the origin — position it later with Transform.

---

## Pattern: array N parts along an axis (shelves, slats, rungs)

**Goal:** N evenly spaced copies between two positions.
**Chain:** `Mesh Line (Count, mode=END_POINTS, start, end)` → `Mesh to Points` → `Instance on Points (instance = the part)`.
**Why a line of points:** points are the cheapest placement anchor; instancing keeps N copies light.
**Gotcha:** `Count <= 0` yields empty geometry (guard in the caller). In END_POINTS mode the second position is supplied via the *Offset* socket as the end location. Keep instances instanced — don't realize unless needed.

---

## Pattern: four corner placements (legs, feet, casters)

**Goal:** points at the four corners of a footprint, optionally inset.
**Chain (simple):** `Mesh Grid (Vertices X=2, Vertices Y=2, Size X=L, Size Y=W)` → `Mesh to Points` → 4 corner points.
**Alternative:** build explicit points and join, when you need non-rectangular layouts.
**Gotcha:** a 2×2 grid gives exactly 4 corner verts. To inset, follow with `Set Position` moving each point toward centre by an Inset amount (sign depends on quadrant — drive from Position via math, or transform per-axis).

---

## Pattern: place instances at points (legs, hardware)

**Goal:** put a part at each point.
**Chain:** `Object Info (asset, transform_space=RELATIVE)` → `Instance on Points (points, instance, rotation, scale)`.
**Or** instance GN-generated geometry: feed the part's geometry straight into the Instance socket (use `GN_InstanceDistribute`).
**Gotcha:** points carry no rotation by default — supply a Rotation field if instances must orient. Asset origin determines where the instance sits; model assets origin-at-base for legs/casters.

---

## Pattern: scatter on a surface (rivets on a panel, knots on wood)

**Goal:** random points across faces, then instance.
**Chain:** `Distribute Points on Faces (density or count)` → `Instance on Points`.
**Gotcha:** distribution uses a Seed; expose it so variants are reproducible. Density scales with surface area — large surfaces explode the count. Prefer Poisson disk mode for even spacing.

---

## Pattern: diagonal brace between two points

**Goal:** a member spanning two structural points at an angle.
**Chain (simple):** build a board, then `Transform` with a computed rotation; or align a line between two positions and instance.
**Gotcha:** computing the rotation to "point from A to B" needs a direction→euler conversion (Align Euler to Vector, or vector math). For a first pass, expose an `Angle` (ANGLE float) and rotate via Transform; refine later.

---

## Pattern: assign materials

**Goal:** give parts the right material.
**Chain:** `Set Material (geometry, material)`. Expose the Material as a `NodeSocketMaterial` so it's pickable in the modifier.
**Gotcha:** Set Material on **instances** applies to the instanced geometry; verify the domain if a material "won't stick." For per-part materials, set material before joining different part streams, or use a Selection field.

---

## Pattern: join multiple part streams

**Goal:** combine surface + legs + shelves + hardware into one output.
**Chain:** feed each stream into one `Join Geometry`, then to Group Output.
**Gotcha:** Join Geometry preserves instances (good). Order doesn't matter for geometry but does for the *first* material index in some edge cases — assign materials per-stream beforehand to be safe.

---

## Pattern: snap a dimension to nominal stock sizes

**Goal:** board thickness/width should match real lumber (e.g. 19 mm, 38 mm), not arbitrary floats.
**Approach:** expose a `NodeSocketMenu` of named sizes (e.g. "1×4", "2×4") and map each to fixed metres inside the group with a `Menu Switch`; let *length* scale freely.
**Gotcha:** Menu sockets and Menu Switch behavior matured across 4.x — verify on your version. Simpler fallback: quantize a float input by rounding to the nearest allowed value with math nodes.

---

## Pattern: optional feature toggle (casters on/off, with/without back)

**Goal:** include a part only when a Bool is true.
**Chain:** build the optional geometry, then `Switch (input_type='GEOMETRY')` choosing between it and empty geometry based on the Bool.
**Gotcha:** the Switch node's socket names/structure changed across versions; confirm the `input_type` enum and socket names on your build. Don't gate by deleting nodes in Python — gate inside the tree so it stays a single editable system.

---

## Pattern: keep it light, realize late

**Goal:** performance.
**Rule:** instance everything repeated; only `Realize Instances` immediately before an operation that requires real geometry (boolean, certain exports) or at the very end if a downstream tool can't read instances.
**Gotcha:** realizing early multiplies memory and kills the main benefit of GN. If the viewport is slow, the first thing to check is an unnecessary Realize.

---

### How the AI should use these

Compose patterns, don't reinvent them. A workbench = board pattern (×n for the top) + corner-points + place-instances (legs) + array pattern (shelves) + brace pattern + scatter/place (hardware) + assign-materials + join. Each pattern maps to one reusable group in the library.
