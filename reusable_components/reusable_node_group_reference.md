# Reusable Node Group Reference

Prose reference for every group builder in `geometry_nodes_node_group_library.py`. For each: exposed inputs/outputs, internal logic, when to use, how to modify, performance, common mistakes.

> Note on the library's intent: these builders are deliberately **clean skeletons**. A few expose parameters that aren't fully wired internally (called out below), because the honest, readable starting point is more useful than an over-engineered graph. Specialize them when you instantiate a specific object.

---

## `make_board_group(name="GN_Board")`
- **Inputs:** Length, Width, Thickness (Float, DISTANCE); Material.
- **Output:** Geometry.
- **Internal logic:** Combine XYZ(L,W,T) → Mesh Cube(Size) → Set Material.
- **When to use:** the atomic rectilinear part — tops, shelves, aprons, panels. Instance it everywhere.
- **How to modify:** add a Bevel float + edge treatment before Set Material; expose as a socket.
- **Performance:** trivial; safe to instance hundreds of times.
- **Common mistakes:** wrong Combine XYZ order — it's (Length=X, Width=Y, Thickness=Z).

## `make_frame_group(name="GN_Frame", board_group=None)`
- **Inputs:** Outer Length, Outer Width, Member Width, Member Thickness (Float, DISTANCE); Material.
- **Output:** Geometry.
- **Internal logic:** four transformed `GN_Board` instances joined into a perimeter.
- **When to use:** aprons, skirts, crate rims, box frames.
- **How to modify:** expose a Corner Style menu for butt vs mitred joints; the member transforms are simple placeholders — refine for exact corner meeting.
- **Performance:** 4 light instances.
- **Common mistakes:** forgetting to pass a `board_group` (one is auto-created if omitted).

## `make_corner_points_group(name="GN_CornerPoints")`
- **Inputs:** Length, Width (Float, DISTANCE); Inset, Z (exposed).
- **Output:** Points (Geometry).
- **Internal logic:** Mesh Grid(2×2, Size X/Y) → Mesh to Points = 4 corners.
- **When to use:** 4-leg/foot/caster placement.
- **How to modify:** **Inset and Z are exposed but not wired** in the skeleton — add a Set Position to apply them; parameterize count for 6-leg layouts.
- **Performance:** negligible.
- **Common mistakes:** expecting points to carry rotation (they don't).

## `make_leg_set_group(name="GN_LegSet")`
- **Inputs:** Points (Geometry); Leg Object (Object); Scale (Float); Realize (Bool).
- **Output:** Geometry.
- **Internal logic:** Object Info(leg, RELATIVE) → Instance on Points → Realize (currently wired straight through).
- **When to use:** legs, posts, balusters, feet.
- **How to modify:** add a Rotation input; gate Realize behind a `GeometryNodeSwitch (GEOMETRY)` so it's truly optional; add Random Scale via Random Value.
- **Performance:** instanced and cheap; only Realize when exporting/booleaning.
- **Common mistakes:** leaving Realize effectively on; check Object Info `transform_space`.

## `make_shelf_array_group(name="GN_ShelfArray", board_group=None)`
- **Inputs:** Count (Int); Length, Depth, Board Thickness (Float, DISTANCE); Bottom Z, Top Z (Float, DISTANCE); Material.
- **Output:** Geometry.
- **Internal logic:** Mesh Line(Count, END_POINTS, BottomZ→TopZ) → Mesh to Points → Instance on Points(`GN_Board`).
- **When to use:** shelving, racks, drawer stacks, ladder rungs.
- **How to modify:** expose equal-spacing vs fixed-pitch; per-shelf depth taper via Index.
- **Performance:** instanced; cheap even for many shelves.
- **Common mistakes:** Count ≤ 0 → empty (guard in caller); unnecessary Realize.

## `make_brace_group(name="GN_Brace", board_group=None)`
- **Inputs:** Length, Section (Float, DISTANCE); Material.
- **Output:** Geometry.
- **Internal logic:** a square-section `GN_Board` (Length × Section × Section).
- **When to use:** stretchers, cross-braces, gussets.
- **How to modify:** add Angle (ANGLE) + Transform for diagonals; Align Euler to Vector for true point-to-point.
- **Performance:** trivial.
- **Common mistakes:** treating it as structural — it's visual only.

## `make_hardware_scatter_group(name="GN_HardwareScatter")`
- **Inputs:** Points (Geometry); Asset (Object); Scale (Float); Rotation (Vector, EULER); Realize (Bool).
- **Output:** Geometry.
- **Internal logic:** Object Info(Asset, RELATIVE) → Instance on Points(Rotation, Scale).
- **When to use:** bolts, casters, brackets, handles, knobs — any pre-made repeated detail.
- **How to modify:** drive Rotation/Scale from fields for variation; switch Asset to a Collection (Collection Info) for variety; gate Realize.
- **Performance:** the main reason to instance — thousands stay cheap.
- **Common mistakes:** realizing by default; asset origin offset; asset modelled at wrong scale.

## `make_set_material_group(name="GN_SetMaterial")`
- **Inputs:** Geometry; Material.
- **Output:** Geometry.
- **Internal logic:** a single Set Material.
- **When to use:** late-stage or per-part material assignment without rewiring.
- **How to modify:** add a Selection (Bool field) to material only part of the geometry.
- **Performance:** negligible.
- **Common mistakes:** material on instances vs realized output — verify domain.

## `make_instance_distribute_group(name="GN_InstanceDistribute")`
- **Inputs:** Points (Geometry); Instance (Geometry); Scale (Float); Realize (Bool).
- **Output:** Geometry.
- **Internal logic:** Instance on Points(Points, Instance, Scale).
- **When to use:** instancing **procedurally-generated** geometry (vs an external asset) — e.g. a generated baluster.
- **How to modify:** add Rotation; Pick Instance + Index for variants.
- **Performance:** instanced; cheap. Keep the instance light.
- **Common mistakes:** feeding heavy realized geometry as the instance.

## `make_debug_dimensions_group(name="GN_DebugBounds")`
- **Inputs:** Geometry.
- **Output:** Bounding Box (Geometry).
- **Internal logic:** Bounding Box node.
- **When to use:** confirming a part's dimensions during development.
- **How to modify:** add Min/Max vector outputs for numeric checks.
- **Performance:** trivial.
- **Common mistakes:** leaving it wired into the final output (ships the box).

---

## Composition note

These compose into whole objects. A workbench, for example: `GN_Board` (top, instanced across depth) + `GN_CornerPoints` → `GN_LegSet` + `GN_ShelfArray` + `GN_Brace` + `GN_HardwareScatter` (casters/bolts) + materials, joined in a top group. Same pieces rearrange into shelving, tables, crates, racks. Add new groups in the same style and document them here.
