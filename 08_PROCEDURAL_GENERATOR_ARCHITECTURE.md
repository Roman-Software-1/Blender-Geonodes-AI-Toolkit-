# 08 — Procedural Generator Architecture (General Blueprint)

A reusable blueprint for building *any* parametric prop generator with Blender Python + Geometry Nodes. This is deliberately object-agnostic: the same architecture produces a workbench, a shelving unit, a crate, a fence, a planter, or a desk. The workbench is just the most-requested instance of it.

> Want a workbench specifically? Give the AI this file + the `reusable_components/` library and the parameters you want. It will instantiate this blueprint for a bench. There is intentionally no separate workbench file — the point of the pack is that you generate it on demand.

---

## The blueprint at a glance

```
PARAMS (one dict)  ──►  build_materials()
                   ──►  build_subgroups()      (atomic + assembly reusable groups)
                   ──►  build_assembly_group() (nests sub-groups, exposes params)
                   ──►  attach_to_object()     (idempotent object + modifier)
                   ──►  apply_params()         (push values, version-correct)
```

Maps directly onto `examples/generator_script_template.py`.

---

## 1. Exposed parameters

Everything a user might tune is an interface socket on the top group, grouped into panels. A generic parameter set:

- **Dimensions** (Float, DISTANCE): overall Length, Depth, Height.
- **Members** (Float, DISTANCE): board/member Thickness, Width; Section for square members.
- **Counts** (Int): number of repeated parts (shelves, slats, posts).
- **Toggles** (Bool): optional features (add shelves, add hardware, add back panel).
- **Styles** (Menu): a small enum that sets defaults for a coherent look.
- **Assets** (Object/Collection): swappable hardware (leg, caster, bolt).
- **Materials** (Material): one socket per material role (primary, secondary, metal).
- **Seed** (Int): for any randomized variation, so results are reproducible.

Rule: if a human would ever want to change it, expose it. If it's a fixed internal constant, bury it.

## 2. Object hierarchy

- One host **mesh object** named `GEN-<Name>` carrying a single `'NODES'` modifier.
- Optionally parent it to an **Empty** named `GEN-<Name>-root` if you'll group several generated objects.
- All generated geometry lives inside the node tree; the object's own mesh stays empty.

## 3. Reusable node groups

Two tiers:
- **Atomic parts** (bottom): `GN_Board`, `GN_Brace`, `GN_CornerPoints` — tiny, single-purpose, reused everywhere.
- **Assemblies** (middle): `GN_ShelfArray`, `GN_LegSet`, `GN_HardwareScatter`, `GN_Frame` — compose atomics into a feature.
- **Top group** (assembly only): nests assemblies + a Join Geometry; exposes the parameters.

All come from `reusable_components/geometry_nodes_node_group_library.py`, documented in `reusable_node_group_reference.md`.

## 4. Reusable Python helper functions

The script never calls raw `bpy` node APIs directly; it calls the helper library (`reusable_components/blender_python_helpers.py`): `get_or_create_node_group`, `clear_node_group`, `new_node`, `link`, `add_group_io`, `expose_socket`, `make_panel`, `add_group_instance`, `ensure_object`, `ensure_nodes_modifier`, `set_modifier_input_by_name`, `make_principled_material`, `auto_layout`, `add_frame`. This is what keeps generated scripts short, correct, and consistent.

## 5. Modular assets and components

Structure procedural, detail instanced (see `07`). Hardware comes in via exposed Object/Collection sockets and is placed by `GN_HardwareScatter`. Swapping the asset = changing one modifier field.

## 6. Scaling vs fixed real-world dimensions

- Work in **metres at real scale**; never bake scale into the object transform.
- **Free-scaling** dimensions: overall Length/Depth/Height.
- **Fixed/snapped** dimensions: member sections and standard hardware → nominal-stock pattern (`06`), not continuous floats.
- Apply transforms on any imported asset so its scale is 1.0 before instancing.

## 7. Style variants

A `Style` Menu socket selects a coherent preset. Implement it as: the menu drives a few internal `Menu Switch` choices (e.g. leg style, member section defaults, material pairing). Keep the *number* of styles small and each one opinionated; styles set defaults, the user can still override individual params.

## 8. What's procedural vs pre-modelled (decision)

| Procedural | Pre-modelled (instanced) |
|---|---|
| Tops, shelves, frames, legs (if simple), aprons, panels | Casters, bolts, brackets, handles, hinges, complex feet |
| Anything that scales with parameters | Anything with a real-world standard size or fiddly detail |

## 9. How the Python script generates the setup

1. Define `PARAMS` (the only user-edited block).
2. Build materials (idempotent).
3. Build atomic + assembly sub-groups (idempotent; reuse atomics).
4. Build the top group: expose params into panels, nest sub-group instances, wire params from Group Input, Join Geometry → Group Output, lay out + frame for readability.
5. `ensure_object` + `ensure_nodes_modifier`, assign the top group.
6. `apply_params` — push `PARAMS` values onto the modifier with the version branch.
7. Optional: `purge_unused()` and a printed report.

## 10. Keeping the system inspectable and editable

- Parameters in the modifier panel (no node-editing needed for normal tweaks).
- Named, double-click-editable sub-groups.
- Panels organize the UI; frames + labels + locations make the graph legible.
- Sensible defaults/min/max so it looks right immediately and can't be broken.

## 11. Safe rerunnability (idempotency)

The non-negotiable that almost no tutorial covers. Every datablock is **get-or-create**, and node groups are **cleared before rebuild**:

```python
tree, created = get_or_create_node_group(name)   # reuse same datablock
clear_node_group(tree)                            # wipe contents, rebuild identically
obj = ensure_object("GEN-Name")                   # reuse same object
mod = ensure_nodes_modifier(obj, "Name", tree)    # reuse same modifier
```

Result: running the script ten times yields one object, one modifier, one set of groups — never `GEN-Name.001` / `GN_Board.002`. Optionally finish with `purge_unused()` to drop any orphaned datablocks from earlier shapes.

---

## Instantiating the blueprint for a workbench (illustrative)

To produce a workbench, the AI fills the blueprint like this (no separate file needed):
- **Dimensions:** Length 1.5–2.4 m, Depth 0.5–0.8 m, Height ~0.9 m.
- **Members:** top boards (Thickness ~0.038 m, Width ~0.14 m), arrayed across Depth.
- **Supports:** `GN_CornerPoints` (inset from edges) → `GN_LegSet` with a chosen leg (square/round/tapered/A-frame via Style menu or Object socket).
- **Shelves:** `GN_ShelfArray` with `Count`, between a Bottom Z and Top Z.
- **Bracing:** `GN_Brace` stretchers between legs (toggle).
- **Hardware:** `GN_HardwareScatter` for casters at the feet (toggle + Object socket) and bolts at joints.
- **Materials:** wood (top/shelves), metal (legs/hardware).
- **Style:** Workshop / Industrial / Rustic presets set leg style + sections + material pairing.

Same blueprint, same library, just specific parameters and sub-group choices — which is exactly the "throw it into Cursor and ask for a bench" experience you want.
