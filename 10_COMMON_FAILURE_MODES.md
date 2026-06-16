# 10 — Common Failure Modes

The mistakes AI-generated Blender GN scripts make most often, why they happen, and the fix. Hand this to the AI and tell it to avoid every item.

---

### 1. The giant flat node tree
**Symptom:** one top-level tree with dozens of unnamed nodes; impossible to edit.
**Cause:** the model builds everything inline instead of decomposing.
**Fix:** nested reusable node groups (`05_NODE_GROUP_ARCHITECTURE_GUIDE.md`). Atomic parts at the bottom, assemblies above, top group is mostly group instances + Join.

### 2. The 4.0 interface-API regression
**Symptom:** `AttributeError: 'GeometryNodeTree' object has no attribute 'inputs'`.
**Cause:** pre-4.0 training data → `node_group.inputs.new(...)`.
**Fix:** `node_group.interface.new_socket(name, in_out, socket_type)`. Always. (`04`, Trap A.)

### 3. The 5.0 modifier-value regression
**Symptom:** script runs on 4.x but parameter values don't apply on 5.0+ (or errors).
**Cause:** `modifier["Socket_2"] = v` is 4.x-only.
**Fix:** branch on `bpy.app.version`; on 5.0+ use `modifier.properties.inputs[id].value = v`. Use the helper `set_modifier_input()`. (`04`, Trap B.)

### 4. Hallucinated node / socket names
**Symptom:** `RuntimeError` on `nodes.new(...)`, or `KeyError` on a socket.
**Cause:** invented identifiers ("TransformGeometry", "FunctionNodeCombineXYZ").
**Fix:** use only verified identifiers (`references/node_reference_summary.md`). Transform geometry is `GeometryNodeTransform`; Combine XYZ is `ShaderNodeCombineXYZ`. If unsure, confirm in the API docs or read the idname from a node made in the UI — don't guess.

### 5. Hardcoded dimensions
**Symptom:** to change a size you must edit the code/graph internals.
**Cause:** values baked into nodes instead of exposed.
**Fix:** every tunable value is an interface socket with a sensible default/min/max, shown in the modifier panel.

### 6. Missing exposed parameters
**Symptom:** the modifier panel is empty or sparse; nothing to tweak.
**Cause:** sockets created internally but not on the **top-level** group, or no INPUT sockets at all.
**Fix:** expose user-facing params on the top group (only top-group INPUTs appear in the modifier). Organize with panels.

### 7. Unclear names
**Symptom:** `NodeGroup`, `NodeGroup.001`, unnamed nodes; unreadable graph.
**Cause:** no naming discipline.
**Fix:** prefix groups (`GN_Role`), objects (`GEN-Name`), materials (`MAT-Name-Role`); set `node.label`; cluster with Frames.

### 8. Poor instancing / everything realized
**Symptom:** slow viewport, huge memory; thousands of unique meshes.
**Cause:** `Realize Instances` used by default, or geometry duplicated instead of instanced.
**Fix:** instance repeated parts (Instance on Points); realize only immediately before a step that requires real geometry (boolean/export). (`06`, `07`.)

### 9. Unnecessary realized geometry
**Symptom:** as above, specifically a Realize node early in the tree.
**Cause:** "to be safe."
**Fix:** delete it. Keep instances instanced as far down the pipeline as possible.

### 10. Duplicated logic
**Symptom:** the same board-making node clump pasted in five places.
**Cause:** no reuse.
**Fix:** one `GN_Board`, instanced. Change propagates everywhere.

### 11. Non-rerunnable scripts (the `.001` plague)
**Symptom:** rerunning spawns `GEN-Name.001`, `GN_Board.002`, stacks duplicate modifiers.
**Cause:** unconditional `.new(...)` for objects/groups/modifiers.
**Fix:** get-or-create everything; `clear_node_group` before rebuild; optional `purge_unused()` at the end. (`08`, §11.)

### 12. Subtype passed as socket_type
**Symptom:** error creating a socket with `'NodeSocketFloatDistance'`.
**Cause:** confusing subtype with base type.
**Fix:** create with the base type (`'NodeSocketFloat'`), then set `sock.subtype = 'DISTANCE'`. (`04`.)

### 13. Reversed link arguments
**Symptom:** links don't appear or geometry doesn't flow.
**Cause:** `links.new(input, output)` (wrong order).
**Fix:** `links.new(output_socket, input_socket)` — output first.

### 14. Wrong domain
**Symptom:** an operation "does nothing."
**Cause:** node set to the wrong domain (e.g. FACE when you meant POINT).
**Fix:** check the node's Domain dropdown / `node.domain`. (`03`, §3.)

### 15. Asset scale / origin problems
**Symptom:** instanced hardware is the wrong size or floats off-surface.
**Cause:** asset not at real-world scale, transforms not applied, or origin misplaced.
**Fix:** real-world scale, apply transforms (scale=1.0), origin where the part should land. (`07`.)

### 16. Undocumented reusable functions / groups
**Symptom:** the AI (or a human) can't safely modify the system later.
**Cause:** helpers and groups created without docstrings or reference entries.
**Fix:** docstring every helper (purpose/params/return/version/failure cases); add each group to `reusable_node_group_reference.md`. (`reusable_components/`.)

### 17. Using MCP to build the whole tree
**Symptom:** flaky, version-sensitive construction; nothing reusable afterward.
**Cause:** treating MCP as the build tool.
**Fix:** build in a script; use MCP only for inspection/screenshots/small edits. (`09`.)

### 18. Relying on `bpy.context` in a headless/odd context
**Symptom:** `context` is `None` or the active object isn't what you expect.
**Cause:** assuming UI context that may not exist (esp. via MCP `execute_code` or background runs).
**Fix:** reference datablocks directly (`bpy.data.objects[...]`), link to `bpy.context.scene.collection` explicitly, avoid depending on selection/active state.

---

## A pre-flight checklist for the AI

Before emitting a script, confirm:
- [ ] Uses `interface.new_socket` (not `inputs.new`).
- [ ] Branches on `bpy.app.version` for modifier values.
- [ ] Only verified node identifiers.
- [ ] Every tunable value exposed on the top group, with panels.
- [ ] Nested reusable groups, not a flat tree.
- [ ] Repeated parts instanced; no needless Realize.
- [ ] Idempotent: get-or-create + clear; reruns don't duplicate.
- [ ] Named groups/objects/materials/nodes; layout + frames.
- [ ] Helpers/groups documented.
- [ ] No dependence on fragile `bpy.context` state.
