# Reusable Components

The actual building blocks the AI uses to assemble procedural systems, plus the reference docs that explain them.

## Files

| File | What it is | When to use |
|---|---|---|
| `blender_python_helpers.py` | **Canonical** helper library — dependency-free `bpy` functions for every step of building a GN system (create/clear groups, nodes, links, interface sockets, panels, objects, modifiers, version-correct value setting, materials, layout). | Always. Paste it at the top of a generator script, or import it. This is the file the templates assume. |
| `geometry_nodes_node_group_library.py` | Ten reusable **node-group builders** (board, frame, corner points, leg set, shelf array, brace, hardware scatter, set-material, instance-distribute, debug bounds). Each returns a clean, parameterized GN group. | When you need ready-made components to nest. Reuse/compose these instead of hand-building common parts. |
| `reusable_function_reference.md` | Prose reference for every function in the helper library (purpose, params, return, version assumptions, example, common modifications, failure cases). | When deciding which helper to call, or modifying one. |
| `reusable_node_group_reference.md` | Prose reference for every node group in the library (exposed inputs/outputs, internal logic, when to use, how to modify, performance, common mistakes). | When choosing or editing a component group. |
| `procedural_node_tree_recipes.md` | Pattern catalog in English + pseudocode (array, scatter, corner points, place instances, brace, materials, join, toggles, snap-to-stock). | When you need the *shape* of a solution before writing nodes. |
| `modification_guide.md` | Rules for safely changing functions/groups without breaking the system (adding params, swapping assets, style variants, preserving rerunnability and readability). | Before extending or refactoring anything here. |

## The golden path

1. Paste `blender_python_helpers.py` into your script (or import it).
2. Build/reuse component groups from `geometry_nodes_node_group_library.py`.
3. Nest them in a top-level assembly group (see `examples/generator_script_template.py`).
4. Expose parameters, wire, join, attach to an object/modifier — all via the helpers.
5. Keep it idempotent so you can rerun forever.

## Two rules that keep this reusable

- **Document as you extend.** A new helper gets a docstring matching the style in `reusable_function_reference.md`; a new group gets an entry in `reusable_node_group_reference.md`.
- **Don't duplicate logic.** If you need a board, instance `GN_Board` — don't paste a new cube clump. One source of truth per part.
