# 05 — Node Group Architecture Guide

How to design reusable nested node groups instead of one giant flat tree. This is the single biggest lever on whether a generated GN system is editable or a write-only mess.

---

## The problem in one picture

**Bad (what AIs default to):** one top-level tree with 80 nodes — primitives, math, transforms, instancing, materials — all at one level, mostly unnamed, sockets unexposed, dimensions hardcoded inline. To change "board thickness" you hunt through the graph for the right Value node. To add a second shelf you copy-paste a clump of nodes.

**Good:** a small top-level tree that mostly contains **instances of named sub-groups**, joined together, with parameters exposed in the modifier. To change board thickness you edit one number in the modifier. To change the board itself you open `GN_Board` once and every board updates.

---

## The function analogy

Treat node groups exactly like functions in code:

| Code | Geometry Nodes |
|---|---|
| function | node group |
| parameters | interface INPUT sockets |
| return value | interface OUTPUT socket(s) |
| calling a function | a `GeometryNodeGroup` node with `.node_tree` set |
| a helper called many times | a sub-group instanced many times |
| `main()` | the top-level group on the modifier |

If you wouldn't write one 800-line function in Python, don't build one 800-node tree in GN.

---

## Decomposition rules

1. **One responsibility per group.** `GN_Board` makes a board. `GN_ShelfArray` stacks boards. `GN_LegSet` places legs. Don't let `GN_ShelfArray` also assign materials and add casters.
2. **Atomic parts at the bottom, assemblies at the top.** Build `GN_Board` first; everything that needs a board instances it. The top group is mostly assembly.
3. **Expose what varies; bury what doesn't.** If a value will ever be tuned by a human, it's an interface socket. If it's a fixed internal constant, keep it inside.
4. **Name everything.** Groups (`GN_Prefix_Role`), nodes (`node.label`), objects (`GEN-Name`), materials (`MAT-Name-Role`). Add Frame nodes to cluster related nodes with a caption.
5. **Single geometry output.** Each group returns one Geometry socket (plus any data outputs it genuinely needs). Join internally before output.
6. **Pass data down via sockets, not globals.** A sub-group should receive everything it needs as inputs — never reach out to scene state. This keeps it reusable across objects.

---

## A typical hierarchy (generic prop)

```
GN_<Thing>                      (top-level group, on the modifier)
├── exposed params (panels: Dimensions / Parts / Hardware / Materials / Style)
├── GN_<Thing>_Surface          (e.g. the top: boards arrayed across depth)
│   └── instances of GN_Board
├── GN_<Thing>_Supports         (legs/posts)
│   ├── GN_CornerPoints
│   └── GN_LegSet (instances a leg object or GN-generated leg)
├── GN_<Thing>_Shelves
│   └── GN_ShelfArray → instances of GN_Board
├── GN_<Thing>_Bracing
│   └── instances of GN_Brace
├── GN_<Thing>_Hardware
│   └── GN_HardwareScatter (instances bolt/caster assets on points)
└── Join Geometry → Group Output
```

The top group's body is mostly: *drop sub-group instance → wire a few params from Group Input → feed Join Geometry.* That's the shape to aim for.

---

## Building this in Python (pattern)

```python
# atomic part first
board = make_board_group("GN_Thing_Board")

# assemblies reuse it
shelves = make_shelf_array_group("GN_Thing_Shelves", board)

# top group nests instances
top, _ = get_or_create_node_group("GN_Thing")
clear_node_group(top)
gin, gout = add_group_io(top)
# ... expose params ...
join = new_node(top, 'GeometryNodeJoinGeometry', location=(500, 0))
sh = add_group_instance(top, shelves, location=(150, 80), label="Shelves")
link(top, gin.outputs["Count"], sh.inputs["Count"])
link(top, sh.outputs["Geometry"], join.inputs["Geometry"])
link(top, join.outputs["Geometry"], gout.inputs["Geometry"])
```

See `examples/generator_script_template.py` for the full skeleton and `reusable_components/geometry_nodes_node_group_library.py` for the sub-group builders.

---

## Keeping it editable by a human

- **Parameters live in the modifier.** A human tweaks the object without opening the node editor.
- **Sub-groups are double-click-editable.** Opening `GN_Board` shows a tiny, comprehensible tree.
- **Panels organize the modifier UI.** Group related params (`make_panel` + `move_to_parent`).
- **Layout + frames** make the node editor legible if they do open it. Set `node.location`; cluster with `add_frame`.
- **Defaults baked sensibly.** Set socket `default_value`/`min`/`max` so the object looks right before any tweaking, and can't be pushed to nonsense values.

---

## When NOT to make a sub-group

Don't over-fragment. A sub-group earns its place when it's (a) reused, (b) independently meaningful, or (c) large enough to clutter its parent. A two-node operation used once should stay inline. The goal is *legibility*, not maximal nesting.
