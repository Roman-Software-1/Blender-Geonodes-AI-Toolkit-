# 11 — Compact Context Pack

The whole pack, condensed into one file you can paste into a quick AI session. If you only load one thing, load this. (Longer files expand on every section here.)

---

## Mission

Write **correct, runnable Blender Python** that builds **clean, modular, editable procedural Geometry Nodes systems**. Anchor: **Blender 4.5 LTS**, handle **5.0+**. No giant flat trees; reusable nested groups; instancing over realizing; every parameter exposed; idempotent scripts.

## Mental model (just enough)

- GN tree = left→right pipeline, run as a `'NODES'` **modifier** on an object.
- Data rides on **domains** (POINT/EDGE/FACE/CORNER/CURVE/INSTANCE) as **attributes**.
- **Fields** (diamond sockets) are per-element recipes, not values; round sockets are single values.
- **Instances** are cheap references placed by *Instance on Points*; **Realize Instances** bakes them (heavy) — do it as late as possible, only if required.
- **Node groups** are functions; nest them. The top group's INPUT sockets become the **modifier's parameters**.

## The two version traps (cause most failures)

**A. Node-group sockets (Blender 4.0+):**
```python
# WRONG (pre-4.0): node_group.inputs.new('NodeSocketFloat','X')
node_group.interface.new_socket(name='X', in_out='INPUT', socket_type='NodeSocketFloat')
```
`socket_type` is a **base** type; set subtype after: `sock.subtype = 'DISTANCE'`.

**B. Setting modifier values (Blender 5.0+):**
```python
if bpy.app.version >= (5, 0, 0):
    mod.properties.inputs[identifier].value = v   # 5.0+
else:
    mod[identifier] = v                            # 4.x
```
Identifiers (e.g. `'Socket_2'`) are assigned by Blender — read them from `interface item.identifier`, don't hardcode.

## Verified node identifiers (don't invent names)

- Primitives: `GeometryNodeMeshCube`, `GeometryNodeMeshGrid`, `GeometryNodeMeshCylinder`, `GeometryNodeMeshLine`.
- Transform geometry: `GeometryNodeTransform` (NOT "TransformGeometry").
- Instancing: `GeometryNodeInstanceOnPoints`, `GeometryNodeRealizeInstances`, `GeometryNodeMeshToPoints`, `GeometryNodeDistributePointsOnFaces`.
- Assets: `GeometryNodeObjectInfo`, `GeometryNodeCollectionInfo`.
- Combine/misc: `GeometryNodeSetMaterial`, `GeometryNodeJoinGeometry`, `GeometryNodeSetPosition`, `GeometryNodeBoundBox`, `GeometryNodeSwitch`.
- Utility (Shader namespace, even in GN trees): `ShaderNodeCombineXYZ`, `ShaderNodeSeparateXYZ`, `ShaderNodeMath`, `ShaderNodeVectorMath`. There is **no** `FunctionNodeCombineXYZ`.
- IO/structure: `NodeGroupInput`, `NodeGroupOutput`, `GeometryNodeGroup`, `NodeFrame`.
- Socket base types: `NodeSocketGeometry/Float/Vector/Int/Bool/Color/Object/Material/Menu/String/Collection`.

## Canonical build sequence

```python
import bpy
# 1) idempotent create + clear
tree = bpy.data.node_groups.get("GN_Thing") or bpy.data.node_groups.new("GN_Thing", 'GeometryNodeTree')
tree.nodes.clear()
for it in list(tree.interface.items_tree): tree.interface.remove(it)
# 2) IO
gin = tree.nodes.new('NodeGroupInput');  gin.location = (-600,0)
gout= tree.nodes.new('NodeGroupOutput'); gout.location= ( 600,0)
# 3) interface (one Geometry OUTPUT min)
tree.interface.new_socket(name="Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
s = tree.interface.new_socket(name="Size", in_out='INPUT', socket_type='NodeSocketFloat')
s.default_value, s.min_value, s.subtype = 1.0, 0.0, 'DISTANCE'
# 4) body (verified ids)
cube = tree.nodes.new('GeometryNodeMeshCube'); cube.location=(0,0)
# 5) links: OUTPUT first
tree.links.new(cube.outputs["Mesh"], gout.inputs["Geometry"])
# 6) object + modifier (idempotent)
obj = bpy.data.objects.get("GEN-Thing")
if obj is None:
    obj = bpy.data.objects.new("GEN-Thing", bpy.data.meshes.new("GEN-Thing"))
    bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.get("Thing")
if mod is None or mod.type!='NODES': mod = obj.modifiers.new("Thing", 'NODES')
mod.node_group = tree
```

## Architecture rules

- Atomic parts (e.g. `GN_Board`) at the bottom; assemblies (`GN_ShelfArray`, `GN_LegSet`) above; top group nests instances + `Join Geometry`.
- One responsibility per group; single Geometry output; pass data via sockets.
- Expose what varies (interface sockets + panels); bury fixed constants.
- Name everything: `GN_Role`, `GEN-Name`, `MAT-Name-Role`, `node.label`, Frames.
- Structure = procedural; detail/hardware = instanced assets via Object/Collection Info.
- Real-world metres; apply asset transforms (scale 1.0); origin where the part lands.

## Idempotency (non-negotiable)

Get-or-create every datablock; clear node groups before rebuild; optional `bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)` at the end. Reruns must yield one object/modifier/group set — never `.001`.

## Top failure modes to avoid

Flat tree · `inputs.new` regression · `modifier["id"]` on 5.0 · hallucinated identifiers · hardcoded dims · no exposed params · everything realized · duplicated logic · non-rerunnable `.001` plague · subtype-as-socket_type · reversed link args · wrong domain · asset scale/origin · undocumented helpers · MCP-as-builder · fragile `bpy.context`.

## Workflow

Plan → define params/groups/assets → write ONE idempotent, version-guarded script → user pastes into Blender Text Editor and runs (Alt+P) → revise from traceback/screenshot → use `ahujasid/blender-mcp` only for **inspection** (`get_scene_info`, `get_object_info`, `get_viewport_screenshot`) and small edits, never to build the tree (brittle, version-sensitive, ephemeral, unsandboxed `execute_code`).

## Minimal helper set (paste if not loading the library)

```python
import bpy
def get_or_create_node_group(n, t='GeometryNodeTree'):
    g=bpy.data.node_groups.get(n); return (g,False) if g else (bpy.data.node_groups.new(n,t),True)
def clear_node_group(tr):
    tr.nodes.clear()
    for it in list(tr.interface.items_tree): tr.interface.remove(it)
def new_node(tr,idn,loc=(0,0),label=None,inputs=None,attrs=None):
    nd=tr.nodes.new(idn); nd.location=loc
    if label: nd.label=label
    if attrs:
        for k,v in attrs.items(): setattr(nd,k,v)
    if inputs:
        for k,v in inputs.items(): nd.inputs[k].default_value=v
    return nd
def link(tr,a,b): return tr.links.new(a,b)   # output, input
def add_group_io(tr):
    return new_node(tr,'NodeGroupInput',(-600,0)), new_node(tr,'NodeGroupOutput',(600,0))
def expose_socket(tr,name,io,st,default=None,min=None,max=None,subtype=None):
    s=tr.interface.new_socket(name=name,in_out=io,socket_type=st)
    if subtype and hasattr(s,'subtype'): s.subtype=subtype
    if default is not None and hasattr(s,'default_value'): s.default_value=default
    if min is not None and hasattr(s,'min_value'): s.min_value=min
    if max is not None and hasattr(s,'max_value'): s.max_value=max
    return s
def ensure_object(name):
    o=bpy.data.objects.get(name)
    if o: return o
    o=bpy.data.objects.new(name,bpy.data.meshes.new(name))
    bpy.context.scene.collection.objects.link(o); return o
def ensure_nodes_modifier(o,mn,ng):
    m=o.modifiers.get(mn)
    if m is None or m.type!='NODES': m=o.modifiers.new(mn,'NODES')
    m.node_group=ng; return m
def set_modifier_input_by_name(mod,tr,name,val):
    ident=None
    for it in tr.interface.items_tree:
        if getattr(it,'item_type',None)=='SOCKET' and it.in_out=='INPUT' and it.name==name:
            ident=it.identifier; break
    if ident is None: return False
    if bpy.app.version>=(5,0,0): mod.properties.inputs[ident].value=val
    else: mod[ident]=val
    return True
```

That's the entire system in one screen. Everything else in the pack is elaboration, examples, and reference.
