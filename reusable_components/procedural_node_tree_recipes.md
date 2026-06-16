# Procedural Node-Tree Recipes

Reusable patterns in plain English + pseudocode. Each says **what** it does, **when** to use it, its **inputs/outputs**, **limitations**, and **how to modify** it. These are the conceptual recipes behind the builders in `geometry_nodes_node_group_library.py` and the prose patterns in `../06_PROCEDURAL_MODELING_PATTERNS.md`.

Pseudocode uses the helper API (`new_node`, `link`, `expose_socket`, etc.).

---

## Recipe: Board / Box

- **What:** a rectangular solid sized L×W×T.
- **When:** any rectilinear stock part (top, shelf, apron, panel).
- **Inputs:** Length, Width, Thickness (Float, DISTANCE); Material.
- **Outputs:** Geometry.
- **Limitations:** centred on origin; no bevel/chamfer by default.
- **How to modify:** add a Bevel float and a treatment before Set Material; expose it.

```
combine = new_node('ShaderNodeCombineXYZ')         # X=L, Y=W, Z=T
cube    = new_node('GeometryNodeMeshCube')
setmat  = new_node('GeometryNodeSetMaterial')
link(L->combine.X); link(W->combine.Y); link(T->combine.Z)
link(combine.Vector -> cube.Size)
link(cube.Mesh -> setmat.Geometry); link(Material -> setmat.Material)
link(setmat.Geometry -> output)
```

---

## Recipe: Linear Array (N parts along an axis)

- **What:** N evenly spaced copies between two positions.
- **When:** shelves, slats, rungs, fence pickets.
- **Inputs:** Count (Int); Start/End positions; the part geometry.
- **Outputs:** Geometry (instances).
- **Limitations:** Count ≤ 0 → empty; instances share orientation.
- **How to modify:** expose fixed-pitch vs equal-spacing; vary per-index via Index.

```
start = CombineXYZ(0,0,BottomZ); end = CombineXYZ(0,0,TopZ)
line  = new_node('GeometryNodeMeshLine', attrs={'mode':'END_POINTS'})
link(Count->line.Count); link(start->line.'Start Location'); link(end->line.Offset)  # end loc in END_POINTS
pts   = new_node('GeometryNodeMeshToPoints'); link(line.Mesh->pts.Mesh)
iop   = new_node('GeometryNodeInstanceOnPoints')
link(pts.Points->iop.Points); link(part.Geometry->iop.Instance)
link(iop.Instances -> output)
```

---

## Recipe: Corner Points (4 placements from a footprint)

- **What:** points at the corners of an L×W rectangle.
- **When:** 4 legs/feet/casters/brackets.
- **Inputs:** Length, Width (Float, DISTANCE); optional Inset, Z.
- **Outputs:** Points (Geometry).
- **Limitations:** points carry no rotation; 2×2 grid = exactly 4 corners.
- **How to modify:** Set Position to inset corners; parameterize count for 6-leg layouts.

```
grid = new_node('GeometryNodeMeshGrid', inputs={'Vertices X':2,'Vertices Y':2})
link(Length->grid.'Size X'); link(Width->grid.'Size Y')
pts  = new_node('GeometryNodeMeshToPoints'); link(grid.Mesh->pts.Mesh)
# optional: Set Position to apply Inset/Z
link(pts.Points -> output)
```

---

## Recipe: Place Instances at Points

- **What:** put a part/asset at each point.
- **When:** legs, casters, bolts, repeated detail.
- **Inputs:** Points; Instance (geometry) OR Asset (Object); Scale; Rotation.
- **Outputs:** Geometry (instances).
- **Limitations:** supply Rotation if orientation matters; asset origin sets seating.
- **How to modify:** drive Scale/Rotation from fields (Random Value, Normal) for variation.

```
# asset variant:
info = new_node('GeometryNodeObjectInfo', attrs={'transform_space':'RELATIVE'})
iop  = new_node('GeometryNodeInstanceOnPoints')
link(Asset->info.Object); link(info.Geometry->iop.Instance)
link(Points->iop.Points); link(Rotation->iop.Rotation); link(Scale->iop.Scale)
link(iop.Instances -> output)
```

---

## Recipe: Scatter on Surface

- **What:** random points across faces, then instance.
- **When:** rivets, knots, surface debris, distributed detail.
- **Inputs:** surface Geometry; Density or Count; Seed.
- **Outputs:** Geometry (instances).
- **Limitations:** density scales with area; large surfaces → huge counts.
- **How to modify:** expose Seed for reproducibility; Poisson mode for even spacing.

```
dist = new_node('GeometryNodeDistributePointsOnFaces')
link(surface->dist.'Mesh' or geometry input)
# set density/seed via inputs
iop  = new_node('GeometryNodeInstanceOnPoints')
link(dist.Points->iop.Points); link(asset.Geometry->iop.Instance)
link(iop.Instances -> output)
```

---

## Recipe: Brace / Stretcher

- **What:** a member between two structural points (horizontal first pass).
- **When:** stretchers between legs, cross-braces.
- **Inputs:** Length, Section (Float, DISTANCE); Material; optional Angle.
- **Outputs:** Geometry.
- **Limitations:** "point A→B" orientation needs a direction→euler step.
- **How to modify:** add Angle + Transform rotation for diagonals; Align Euler to Vector for true A→B.

```
board = instance of GN_Board (Length, Section, Section)
# optional Transform with rotation for a diagonal
link(board.Geometry -> output)
```

---

## Recipe: Assign Materials

- **What:** attach a material to a stream.
- **When:** per-part or final material assignment.
- **Inputs:** Geometry; Material.
- **Outputs:** Geometry.
- **Limitations:** on instances, applies to instanced geometry — check domain.
- **How to modify:** add a Selection (Bool field) to material part of the geometry.

```
setmat = new_node('GeometryNodeSetMaterial')
link(Geometry->setmat.Geometry); link(Material->setmat.Material)
link(setmat.Geometry -> output)
```

---

## Recipe: Join Streams

- **What:** merge multiple part streams into one output.
- **When:** combining structure + legs + shelves + hardware.
- **Inputs:** any number of Geometry streams.
- **Outputs:** Geometry.
- **Limitations:** assign per-stream materials before joining to avoid index surprises.
- **How to modify:** none needed; it's a sink.

```
join = new_node('GeometryNodeJoinGeometry')
for stream in streams: link(stream -> join.Geometry)   # multi-input
link(join.Geometry -> output)
```

---

## Recipe: Optional Feature Toggle

- **What:** include geometry only when a Bool is true.
- **When:** casters on/off, with/without back panel.
- **Inputs:** Bool; the optional Geometry.
- **Outputs:** Geometry.
- **Limitations:** Switch socket names/`input_type` vary across versions — verify.
- **How to modify:** chain multiple Switches for several toggles.

```
sw = new_node('GeometryNodeSwitch', attrs={'input_type':'GEOMETRY'})
link(Bool->sw.Switch); link(optional.Geometry->sw.True)   # False = empty
link(sw.Output -> join)
```

---

## Recipe: Snap to Nominal Stock

- **What:** quantize a dimension to real lumber/hardware sizes.
- **When:** member sections, standard fasteners.
- **Inputs:** a Menu of named sizes, or a float to quantize.
- **Outputs:** a fixed metre value.
- **Limitations:** Menu/Menu Switch matured across 4.x — verify on your build.
- **How to modify:** fallback = round a float to nearest allowed value with math nodes.

```
menu = expose_socket('Section', 'INPUT', 'NodeSocketMenu')
# Menu Switch maps each label -> fixed metres internally
```

---

## Recipe: Realize Late

- **What:** keep instances until an operation needs real geometry.
- **When:** before boolean/export only.
- **Inputs:** instances.
- **Outputs:** realized Geometry.
- **Limitations:** realizing multiplies memory/cost.
- **How to modify:** gate with a Bool so the user opts in.

```
realize = new_node('GeometryNodeRealizeInstances')
link(instances -> realize.Geometry); link(realize.Geometry -> output)  # only if required
```

---

### Composing recipes

A prop = Board (×n for surface) + Corner Points + Place Instances (legs) + Linear Array (shelves) + Brace + Scatter/Place (hardware) + Assign Materials + Join, with Toggles and Snap-to-Stock where appropriate, Realized only if a downstream step demands it. Each recipe ↔ one reusable group.
