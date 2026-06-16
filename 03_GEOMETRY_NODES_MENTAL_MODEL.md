# 03 — Geometry Nodes Mental Model

The concepts an AI must hold correctly to write GN scripts that make sense. Kept compact; this is intuition, not an API reference (that's `04`).

*Primary source: the Blender Manual, Geometry Nodes section (docs.blender.org/manual/en/latest/modeling/geometry_nodes/). Socket-language visuals: Richard Yot's GN cheat sheet.*

---

## 1. Geometry flow

A Geometry Nodes tree is a **left-to-right pipeline**. Geometry enters, passes through nodes that transform it, and leaves. The thick connection carrying meshes/curves/points/instances is the **geometry socket** (green). Think of it like a Unix pipe: each node reads geometry, does one thing, passes it on.

The tree runs as a **modifier** on an object. The object's own mesh data is the starting geometry (often empty — you generate from scratch), and the modifier's output replaces what's displayed.

## 2. The data types that flow

A single geometry socket can carry several kinds of data at once, in a `GeometrySet`:
- **Mesh** — verts/edges/faces.
- **Curve** — control points / splines.
- **Point cloud** — bare points (great as placement anchors).
- **Instances** — lightweight references to other geometry (see §6).
- **Volume** — grids (less common for hard-surface props).

Most prop generators work in mesh + points + instances.

## 3. Domains

Data lives on a **domain** — the "where" an attribute is stored:
- `POINT` (vertices / points)
- `EDGE`
- `FACE`
- `CORNER` (face corners; for UVs, split normals)
- `CURVE` / `SPLINE`
- `INSTANCE`

When you "store a value per vertex," that's the POINT domain. Many nodes have a **Domain** dropdown that decides which elements they act on. Choosing the wrong domain is a common source of "nothing happened."

## 4. Attributes

An **attribute** is named data stored on a domain — e.g. `position` (POINT, vector), `normal`, `material_index`, or any custom attribute you create (`my_value`). Attributes are how information rides along with geometry through the pipeline.

- Built-in attributes you'll use constantly: **Position**, **Index**, **Normal**, **ID**.
- You can **Capture** an attribute at one point in the tree and read it later (Capture Attribute node) — essential when a value must be "frozen" before geometry is duplicated or instanced.
- **Store Named Attribute** writes a custom attribute; **Named Attribute** reads one back.

## 5. Fields

This is the concept that confuses everyone. A **field** is not a value — it's a *function waiting to be evaluated per element*. The diamond-shaped sockets carry fields.

- `Position` is a field: "give me the position **of each element** in whatever geometry you plug me into." It has no value until a node evaluates it against actual geometry.
- A constant (e.g. the number `2.0`) is a **single value**, shown as a normal round socket. It can be promoted to a field trivially (the same value everywhere).
- Nodes like **Set Position** take a field input (the new positions) and evaluate it across the POINT domain.

Mental shortcut: **round socket = one value; diamond socket = a recipe evaluated per element.** When you wire `Index` → some math → `Set Position`, you're describing a per-element rule, not a single number.

## 6. Instances vs realized geometry

**Instances** are references: "put a copy of *this geometry* at *each of these points*." A thousand instanced bolts cost almost nothing because Blender stores the bolt once and a list of transforms.

- **Instance on Points** is the workhorse: points in, instance geometry in, instances out.
- Instances keep their own transform (position/rotation/scale) and can be driven by fields.

**Realized geometry** is the opposite: **Realize Instances** bakes every instance into actual, unique mesh data. Now those thousand bolts are a thousand real meshes — heavy.

**Rule of thumb:** stay instanced as long as possible. Only realize when you must — e.g. before a boolean operation that needs real geometry, or right before export to a format that doesn't carry instances. Unnecessary `Realize Instances` is one of the top performance mistakes in AI-generated trees.

## 7. Node groups

A **node group** is a reusable sub-tree with its own inputs and outputs — exactly like a function in code. You build it once (`GN_Board`) and drop instances of it wherever you need a board. Editing the group updates every place it's used.

- Inside a group, a **Group Input** node provides the parameters and a **Group Output** node returns the result.
- The group's parameters are defined by its **interface** (see §9).
- Nesting groups (a `GN_Workbench` that contains `GN_Board`, `GN_LegSet`, `GN_ShelfArray`) is how you avoid the dreaded giant flat tree.

## 8. The modifier

The **Geometry Nodes modifier** (type `'NODES'`) is what runs a top-level group on an object. Its panel in the Modifier Properties shows the group's exposed INPUT sockets as editable fields — that's how a human tweaks parameters without opening the node editor. One object can have a GN modifier pointing at one top-level group.

## 9. Sockets and the interface

A group's **interface** is the typed list of its inputs and outputs — its function signature.
- Each interface item is a **socket** with a type (`NodeSocketFloat`, `NodeSocketGeometry`, `NodeSocketVector`, …), an `INPUT`/`OUTPUT` direction, and properties (default, min/max, subtype, description).
- INPUT sockets on the **top-level** group become the **modifier's editable parameters**.
- Sockets can be organized into **panels** (collapsible groups in the modifier UI), e.g. "Dimensions," "Hardware."

The interface is created in Python via `node_tree.interface.new_socket(...)` (Blender 4.0+). This is the single most version-sensitive part of GN scripting — see `04_BLENDER_PYTHON_NODE_TREE_GUIDE.md`.

---

## One-paragraph summary for the AI

Geometry flows left→right through a node tree run as a `'NODES'` modifier. Data lives on domains (POINT/EDGE/FACE/…) as attributes; **fields** (diamond sockets) are per-element recipes, not values. **Instances** are cheap references placed by *Instance on Points*; **realize** them only when unavoidable. **Node groups** are reusable functions; nest them to avoid flat trees. A group's **interface** defines its typed inputs/outputs, and the top group's INPUT sockets appear as the modifier's editable parameters. Build the interface with `interface.new_socket` (4.0+), and remember that setting those parameter *values* on the modifier differs between 4.x and 5.0+.
