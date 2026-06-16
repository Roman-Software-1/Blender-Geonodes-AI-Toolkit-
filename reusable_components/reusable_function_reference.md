# Reusable Function Reference

Prose reference for every function in `blender_python_helpers.py`. For each: purpose, parameters, return, version assumptions, example, common modifications, failure cases. The source file's docstrings carry the same information inline.

---

## Version helpers

### `blender_version()`
- **Purpose:** get `bpy.app.version` as `(major, minor, patch)` for branching.
- **Params:** none. **Returns:** tuple[int,int,int].
- **Version:** all. **Example:** `if blender_version() >= (5,0,0): ...`
- **Failure:** none.

### `is_5_or_newer()`
- **Purpose:** boolean for the 5.0 modifier-value split.
- **Params:** none. **Returns:** bool.
- **Version:** all. **Example:** `if is_5_or_newer(): ...`
- **Failure:** none.

---

## Idempotency / get-or-create

### `get_or_create_node_group(name, tree_type='GeometryNodeTree')`
- **Purpose:** fetch a node group by exact name or create it — the basis of rerun-safe scripts.
- **Params:** `name` (exact datablock name), `tree_type` (`'GeometryNodeTree'` or `'ShaderNodeTree'`).
- **Returns:** `(node_group, created_bool)`.
- **Version:** all. **Example:** `tree, created = get_or_create_node_group("GN_Board")`.
- **Common mods:** pass `'ShaderNodeTree'` for material graphs.
- **Failure:** if a group of that name exists with a different tree type, it's still returned — check `.bl_idname` if mixing.

### `clear_node_group(tree)`
- **Purpose:** wipe all nodes + interface items so a rebuild is identical, not additive.
- **Params:** `tree`. **Returns:** None.
- **Version:** 4.0+ (uses `interface.items_tree`).
- **Example:** `clear_node_group(tree)` right after get-or-create.
- **Common mods:** none usually.
- **Failure:** on ≤3.6 there is no `.interface` (this pack is 4.x+). Iterating the live collection while removing would skip items — the function snapshots to `list()` first.

### `ensure_object(name, mesh_name=None)`
- **Purpose:** get-or-create a mesh object to host the modifier.
- **Params:** `name`; optional `mesh_name` (defaults to `name`).
- **Returns:** Object (linked to the scene collection).
- **Version:** all. **Example:** `obj = ensure_object("GEN-Thing")`.
- **Common mods:** relink to a custom collection after creation if needed.
- **Failure:** if `name` exists but isn't a MESH object, it's returned unchanged — check `obj.type`.

### `ensure_nodes_modifier(obj, mod_name, node_group)`
- **Purpose:** get-or-create a `'NODES'` modifier and point it at a group.
- **Params:** `obj`, `mod_name`, `node_group`.
- **Returns:** NodesModifier.
- **Version:** creation/assignment stable; setting values is not (use `set_modifier_input`).
- **Example:** `mod = ensure_nodes_modifier(obj, "Thing", tree)`.
- **Common mods:** guard against a same-named non-NODES modifier if you mix types.
- **Failure:** reuses an existing modifier of the same name; the function checks `type != 'NODES'` and recreates if needed.

### `ensure_material(name)`
- **Purpose:** get-or-create a material with nodes enabled.
- **Params:** `name`. **Returns:** Material.
- **Version:** all. **Example:** `mat = ensure_material("MAT-Wood")`.
- **Common mods:** clear `mat.node_tree` yourself for a clean shader rebuild.
- **Failure:** returns existing material unmodified (won't reset an existing graph).

---

## Node creation & linking

### `new_node(tree, idname, location=(0,0), label=None, inputs=None, attrs=None)`
- **Purpose:** create a node and optionally preset its label, non-socket attrs, and unlinked input defaults. The workhorse.
- **Params:** `idname` (verified identifier), `location`, `label`, `inputs` ({socket: value}), `attrs` ({prop: value} for non-socket props like `operation`/`domain`).
- **Returns:** Node.
- **Version:** identifiers verified to current API; some utility nodes live in the Shader namespace (expected).
- **Example:** `m = new_node(tree, 'ShaderNodeMath', attrs={'operation':'MULTIPLY'})`.
- **Common mods:** extend to set `node.parent` (frame) inline.
- **Failure:** `RuntimeError` on a bad `idname` (the #1 AI error); `KeyError` if an `inputs`/`attrs` key doesn't exist on that node.

### `link(tree, from_socket, to_socket)`
- **Purpose:** connect an output to an input.
- **Params:** `from_socket` (OUTPUT), `to_socket` (INPUT).
- **Returns:** NodeLink.
- **Version:** all. **Example:** `link(tree, cube.outputs["Mesh"], gout.inputs["Geometry"])`.
- **Common mods:** none.
- **Failure:** reversing args silently mis-links; mismatched types may auto-convert or drop.

### `add_group_io(tree, in_label="Group Input", out_label="Group Output")`
- **Purpose:** add Group Input/Output nodes.
- **Returns:** `(gin, gout)`.
- **Version:** all. **Example:** `gin, gout = add_group_io(tree)`.
- **Failure:** these only show sockets that exist in `tree.interface` — expose sockets first.

### `add_group_instance(parent_tree, child_group, location=(0,0), label=None)`
- **Purpose:** nest a sub-group as a `GeometryNodeGroup` node.
- **Returns:** Node (with `.node_tree = child_group`).
- **Version:** all. **Example:** `b = add_group_instance(top, board_group, label="Shelf board")`.
- **Common mods:** set instance input defaults via `b.inputs["X"].default_value`.
- **Failure:** self-referential nesting = recursion; keep the hierarchy acyclic.

---

## Interface (parameters) — Blender 4.0+

### `expose_socket(tree, name, in_out, socket_type, default=None, min=None, max=None, subtype=None, description="", parent_panel=None)`
- **Purpose:** create an interface socket (an exposed parameter) and set its properties.
- **Params:** `socket_type` must be a **base** type (`'NodeSocketFloat'`, …); `subtype` (e.g. `'DISTANCE'`) applied after creation; `parent_panel` to nest under a panel.
- **Returns:** NodeTreeInterfaceSocket.
- **Version:** 4.0+ only. **Example:** `expose_socket(tree,"Length",'INPUT','NodeSocketFloat',default=1.5,min=0,subtype='DISTANCE')`.
- **Common mods:** add more property passthroughs (e.g. `attribute_domain`) as needed.
- **Failure:** passing a subtype as `socket_type` errors; wrong default type errors (vectors need 3-tuples); default/min/max on a Geometry socket are ignored.

### `make_panel(tree, name, default_closed=False)`
- **Purpose:** create a modifier-UI panel to group parameters.
- **Returns:** NodeTreeInterfacePanel.
- **Version:** 4.0+ (4.1+ most reliable). **Example:** `dims = make_panel(tree,"Dimensions")`.
- **Failure:** some 4.0.x point releases had panel quirks.

### `move_socket_to_panel(tree, socket, panel, to_index=0)`
- **Purpose:** move an existing socket into a panel.
- **Returns:** None. **Version:** 4.0+ (`interface.move_to_parent`).
- **Example:** `move_socket_to_panel(tree, s_len, dims, 0)`.
- **Failure:** out-of-range index clamps; cross-tree panel is invalid.

### `iter_input_sockets(tree)`
- **Purpose:** yield INPUT sockets in order (skips panels/outputs).
- **Returns:** generator of sockets. **Version:** 4.0+.
- **Example:** `for s in iter_input_sockets(tree): ...`.
- **Failure:** none (filters by `item_type`).

---

## Setting exposed values on the modifier (version-split)

### `get_input_identifier(tree, socket_name)`
- **Purpose:** resolve a display name to Blender's auto-assigned `identifier` (e.g. `'Socket_2'`).
- **Returns:** str or None. **Version:** 4.0+.
- **Example:** `ident = get_input_identifier(tree, "Length")`.
- **Failure:** duplicate display names are ambiguous (first match wins) — keep names unique.

### `set_modifier_input(mod, identifier, value)`
- **Purpose:** set an exposed value version-correctly (the 5.0 trap).
- **Version:** 4.x → `mod[identifier]=value`; 5.0+ → `mod.properties.inputs[identifier].value=value`.
- **Example:** `set_modifier_input(mod, ident, 1.5)`.
- **Common mods:** for 4.x attribute inputs, also set `mod[f"{id}_use_attribute"]` and `mod[f"{id}_attribute_name"]`.
- **Failure:** wrong identifier → KeyError.

### `set_modifier_input_by_name(mod, tree, socket_name, value)`
- **Purpose:** convenience — set by display name (resolves identifier, then delegates).
- **Returns:** bool (False if name not found). **Version:** 4.x/5.x.
- **Example:** `set_modifier_input_by_name(mod, tree, "Length", 1.8)`.
- **Failure:** see the two functions above.

---

## Materials

### `make_principled_material(name, base_color=(0.8,0.8,0.8,1), roughness=0.5, metallic=0.0)`
- **Purpose:** get-or-create a material and set basic Principled values.
- **Returns:** Material. **Version:** Base Color/Roughness/Metallic names stable 4.x–5.x (some other Principled inputs renamed in 4.0).
- **Example:** `make_principled_material("MAT-Metal", (0.3,0.3,0.33,1), 0.35, 0.9)`.
- **Failure:** if an existing material lacks a Principled node, it skips silently.

---

## Layout & readability

### `auto_layout(tree, x_step=220, y_step=0, start=(-600,0))`
- **Purpose:** crude left-to-right placement so graphs aren't stacked at the origin.
- **Returns:** None. **Version:** all.
- **Example:** `auto_layout(tree)`.
- **Failure:** ignores connectivity — branchy trees still need manual `location`.

### `add_frame(tree, label, nodes, color=None)`
- **Purpose:** visually cluster nodes under a labelled Frame.
- **Returns:** Node (frame). **Version:** all.
- **Example:** `add_frame(tree, "Legs", [n1, n2, n3])`.
- **Failure:** all `nodes` must belong to `tree`.

---

## Hygiene

### `purge_unused()`
- **Purpose:** drop orphaned datablocks (File > Clean Up > Purge equivalent).
- **Returns:** None. **Version:** modern (3.x+).
- **Example:** call at the end of a rebuild.
- **Failure:** purges anything with zero users — link datablocks you intend to keep first.

### `_selfcheck()`
- **Purpose:** build a trivial cube generator to confirm the helpers run on the current Blender. Safe to delete.
- **Example:** run the file directly in Blender's Text Editor.
