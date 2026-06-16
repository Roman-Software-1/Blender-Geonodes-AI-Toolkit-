# 07 — Asset-Based Workflow

When to generate geometry procedurally vs. instance a pre-modelled asset, and how to keep real-world scale correct.

---

## The core decision: procedural vs pre-modelled

| Make it **procedural** when… | Use a **pre-modelled asset** when… |
|---|---|
| It's rectilinear and parameter-driven (boards, frames, shelves, panels) | It has fiddly detail that's tedious in nodes (bolts, casters, hinges, handles, brackets) |
| Dimensions must respond to user parameters | The part is a fixed real-world object reused at a fixed size |
| You want it to scale/array cleanly | Modelling it procedurally would be more nodes than it's worth |
| It defines the object's footprint/structure | It's surface detail or hardware |

**Heuristic:** *structure is procedural; detail is instanced.* The frame of a workbench is generated; the casters bolted to its feet are instanced assets.

---

## How assets enter a GN tree

Two nodes bring external geometry in:
- **Object Info** (`GeometryNodeObjectInfo`) — pulls one object's geometry. Set `transform_space` (`'ORIGINAL'` keeps the asset's own transform; `'RELATIVE'` brings it relative to the modified object). Use this for a single hardware type.
- **Collection Info** (`GeometryNodeCollectionInfo`) — pulls a whole collection, optionally as separate instances. Use this for *variety* (e.g. a collection of three bolt types, picked per point).

Then **Instance on Points** places the asset at computed points. Keep it instanced.

---

## Scale: the rule that prevents 90% of asset pain

**Keep everything at real-world scale, in metres, and never bake scale into object transforms.**

- Model/import hardware assets at their true size (an M8 bolt ~ a few cm). Then a caster placed in a real-metre scene just *fits*.
- **Apply transforms** on assets (Object > Apply > All Transforms) so their object scale is 1.0 before you instance them — otherwise Object Info may carry unexpected scaling depending on `transform_space`.
- Generate procedural parts at true size from the start (a 1.5 m bench top is `Length = 1.5`).
- If you must resize an instanced asset, do it with the Instance on Points **Scale** input (a clean, local scale), not by scaling the host object.

### When scaling an asset IS appropriate
- Cosmetic size variation (slightly different bolt sizes) → drive the instance Scale with a Random Value, within a believable range.
- Adapting a generic asset to a parameter (a handle that should match drawer width) → scale only the relevant axis, and be honest that it distorts the asset.

### When to preserve real dimensions
- Anything with a real-world standard: fasteners, casters (a 75 mm caster is 75 mm), electrical fittings, standard lumber sections. Snap these to fixed sizes (see the nominal-stock pattern in `06`) rather than scaling continuously.

---

## Asset origins matter

The instance sits at the asset's **origin**. Model assets with the origin where it should land on a point:
- Legs / casters: origin at the **base** (so they stand on the floor plane).
- Bolts: origin at the **bearing face** (so they sit flush on a surface).
- Handles: origin at the **mounting point**.

A mismatched origin offsets every copy identically — a quick tell when "all the bolts float above the surface."

---

## Combining procedural + asset cleanly

A typical hybrid object:
1. **Procedural structure** — frame, top, shelves, legs (generated from parameters).
2. **Computed placement points** — from the structure (corner points, edge points, scattered points).
3. **Instanced assets at those points** — hardware via Object/Collection Info → Instance on Points.
4. **One Join Geometry** — merge structure + hardware.
5. **Realize only if needed** — e.g. for export to a format without instances.

This keeps the heavy, repeated detail instanced (cheap) while the structure stays parametric.

---

## Sourcing assets

The `ahujasid/blender-mcp` server can pull assets from PolyHaven / Sketchfab / Hyper3D (optional, asset-tool-dependent). That's a fine way to *acquire* a caster or bolt to instance — but the **placement logic still belongs in your script's node tree**, not in MCP. Treat MCP asset tools as a way to get raw parts into the file; instance and arrange them procedurally.

---

## For the AI: a checklist before instancing an asset

- Is this detail (instance) or structure (generate)? 
- Is the asset at real-world scale with applied transforms?
- Is its origin where it should land?
- Am I instancing (cheap) rather than realizing (heavy)?
- Is the asset referenced via an exposed `NodeSocketObject`/`NodeSocketCollection` so the user can swap it?
