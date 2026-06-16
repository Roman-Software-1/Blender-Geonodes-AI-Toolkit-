# 04 — Blender Python Node-Tree Guide

How to create Geometry Nodes systems in Python correctly, with the version warnings that cause most failures. This is the technical heart of the pack.

**Anchor:** Blender 4.5 LTS. **Also handles:** 5.0+. All identifiers were verified against `docs.blender.org/api/current`. Where a value is runtime- or version-dependent, it says so.

---

## The two version traps (read this first)

### Trap A — node-group sockets (changed in Blender 4.0)

```python
# ❌ WRONG on Blender 4.0+ (this is pre-4.0 API; raises AttributeError)
node_group.inputs.new('NodeSocketFloat', 'Length')
node_group.outputs.new('NodeSocketGeometry', 'Geometry')

# ✅ CORRECT on Blender 4.0+ (4.1, 4.2, 4.3, 4.4, 4.5, 5.x)
node_group.interface.new_socket(
    name='Length', in_out='INPUT', socket_type='NodeSocketFloat')
node_group.interface.new_socket(
    name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
```
Error you'll see if you regress: `AttributeError: 'GeometryNodeTree' object has no attribute 'inputs'`.
*Source: Blender 4.0 Python API release notes; developer.blender.org T103150.*

### Trap B — setting parameter VALUES on the modifier (changed in Blender 5.0)

```python
# 4.x  (IDProperty access, keyed by socket identifier)
modifier["Socket_2"] = 1.5

# 5.0+ (RNA property access)
modifier.properties.inputs["Socket_2"].value = 1.5
```
Use a version branch (the helper `set_modifier_input()` does this for you):
```python
if bpy.app.version >= (5, 0, 0):
    modifier.properties.inputs[identifier].value = value
else:
    modifier[identifier] = value
```
*Source: Blender 5.0 Python API release notes.*

---

## The canonical build sequence

Every generator follows the same shape:

```python
import bpy

# 1) Idempotent create + clear (rerun-safe)
tree = bpy.data.node_groups.get("GN_Thing") or bpy.data.node_groups.new("GN_Thing", 'GeometryNodeTree')
tree.nodes.clear()
for item in list(tree.interface.items_tree):
    tree.interface.remove(item)

# 2) Group IO nodes
gin  = tree.nodes.new('NodeGroupInput');  gin.location  = (-600, 0)
gout = tree.nodes.new('NodeGroupOutput'); gout.location = ( 600, 0)

# 3) Interface (parameters). One Geometry OUTPUT minimum.
tree.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
size = tree.interface.new_socket(name="Size", in_out='INPUT', socket_type='NodeSocketFloat')
size.default_value = 1.0
size.min_value = 0.0
size.subtype = 'DISTANCE'   # subtype set AFTER creation (see below)

# 4) Body nodes (verified identifiers)
cube = tree.nodes.new('GeometryNodeMeshCube'); cube.location = (0, 0)

# 5) Links: output first, input second
tree.links.new(cube.outputs["Mesh"], gout.inputs["Geometry"])

# 6) Object + modifier (idempotent)
obj = bpy.data.objects.get("GEN-Thing")
if obj is None:
    me = bpy.data.meshes.new("GEN-Thing")
    obj = bpy.data.objects.new("GEN-Thing", me)
    bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.get("Thing")
if mod is None or mod.type != 'NODES':
    mod = obj.modifiers.new("Thing", 'NODES')
mod.node_group = tree
```

The helper library (`reusable_components/blender_python_helpers.py`) wraps every one of these steps; prefer it over raw calls.

---

## API reference (verified current signatures)

### Node trees
- Create: `bpy.data.node_groups.new(name, 'GeometryNodeTree')` → `GeometryNodeTree`.
- Fetch: `bpy.data.node_groups.get(name)` → group or `None`.
- Type string for GN: `'GeometryNodeTree'` (shader is `'ShaderNodeTree'`).

### Nodes
- Create: `tree.nodes.new(idname)` → `Node`. `idname` MUST be a real identifier (see `references/node_reference_summary.md`); a bad one raises `RuntimeError`.
- Position: `node.location = (x, y)`.
- Label: `node.label = "Readable name"`.
- Non-socket properties: plain attributes, e.g. `math_node.operation = 'MULTIPLY'`, `set_pos.domain = 'POINT'`, `obj_info.transform_space = 'RELATIVE'`.
- Preset an unlinked input's value: `node.inputs["Size"].default_value = (1,1,1)` (by name or index).
- Clear all nodes: `tree.nodes.clear()`.

### Links
- Connect: `tree.links.new(output_socket, input_socket)` → `NodeLink`. **Output first.**
- Access sockets: `node.outputs["Mesh"]`, `node.inputs["Geometry"]` (by name or index).

### Interface (Blender 4.0+)
- New socket: `tree.interface.new_socket(name, description="", in_out='INPUT', socket_type='NodeSocketFloat', parent=None)` → `NodeTreeInterfaceSocket`.
  - `socket_type` takes a **base** type only. Valid: `'NodeSocketGeometry'`, `'NodeSocketFloat'`, `'NodeSocketVector'`, `'NodeSocketInt'`, `'NodeSocketBool'`, `'NodeSocketColor'`, `'NodeSocketObject'`, `'NodeSocketMaterial'`, `'NodeSocketString'`, `'NodeSocketMenu'`, `'NodeSocketImage'`, `'NodeSocketCollection'`.
  - **Subtypes are NOT valid `socket_type` arguments.** Don't pass `'NodeSocketFloatDistance'`. Create with `'NodeSocketFloat'`, then `sock.subtype = 'DISTANCE'`.
- Socket properties (set after creation): `.default_value`, `.min_value`, `.max_value`, `.subtype`, `.description`, `.identifier` (read-only; assigned by Blender).
  - Float subtypes: `'NONE'`, `'DISTANCE'`, `'FACTOR'`, `'ANGLE'`, `'PERCENTAGE'`, `'TIME'`, …
  - Vector subtypes: `'NONE'`, `'TRANSLATION'`, `'XYZ'`, `'DIRECTION'`, `'EULER'`, …
- New panel: `tree.interface.new_panel(name, description="", default_closed=False)` → `NodeTreeInterfacePanel`.
- Move a socket into a panel: `tree.interface.move_to_parent(item, parent_panel, to_index)`.
- Iterate: `for item in tree.interface.items_tree:` — items are panels and sockets; filter with `item.item_type == 'SOCKET'` and `item.in_out`.
- Remove an item: `tree.interface.remove(item)`.
*Source: docs.blender.org/api/current/bpy.types.NodeTreeInterface.html and …NodeTreeInterfaceSocket.html.*

> **Docs quirk:** the auto-generated `new_socket` page may render `socket_type` with a misleading `'DEFAULT'` enum. It actually takes the socket bl_idname string shown above. Confirmed via working community code and the per-socket-type docs.

### Nesting groups
- Instance a sub-group: `n = tree.nodes.new('GeometryNodeGroup'); n.node_tree = child_group`.
- The sub-group's interface sockets appear on that node as inputs/outputs.

### Modifier
- Create: `obj.modifiers.new(name, 'NODES')` → `NodesModifier`.
- Assign group: `mod.node_group = tree`.
- Set exposed values: **version-branched** (Trap B above). Identifiers come from `interface_socket.identifier` (e.g. `'Socket_2'`); read them at runtime rather than hardcoding.
- Attribute-vs-value inputs (4.x): a socket exposed as an attribute uses companion keys `mod["<id>_use_attribute"] = True` and `mod["<id>_attribute_name"] = "my_attr"`. The pack's helpers set plain values; handle attribute inputs explicitly if you need them.

### Materials
- Create: `bpy.data.materials.new(name)`; enable nodes: `mat.use_nodes = True`.
- Principled inputs (stable names): `"Base Color"`, `"Roughness"`, `"Metallic"`. Note some Principled inputs were renamed in 4.0 (e.g. `"Subsurface"` → `"Subsurface Weight"`); verify if you set those.

---

## Reading identifiers at runtime (don't hardcode `Socket_2`)

```python
def input_identifier(tree, display_name):
    for it in tree.interface.items_tree:
        if getattr(it, "item_type", None) == 'SOCKET' and it.in_out == 'INPUT' and it.name == display_name:
            return it.identifier
    return None
```
Then set the value with the version branch. This keeps scripts robust when Blender assigns identifiers in an order you didn't predict.

---

## Minimal version-guard boilerplate to put at the top of generated scripts

```python
import bpy
BV = bpy.app.version
IS_5 = BV >= (5, 0, 0)
assert BV >= (4, 0, 0), "This script uses the 4.0+ interface API. Upgrade Blender."
```

---

## When hand-coding a graph is too fiddly

For a genuinely complex node graph, it can be faster to **build it once in the UI and export it to Python** with the NodeToPython add-on (supports Blender 4.2–5.1), then clean up the export into a reusable function. The pack still prefers hand-written groups for clarity and parameterization, but this is a legitimate escape hatch — note it to the user rather than producing a sprawling hand-written graph that's hard to verify.
