# Node Reference Summary

Verified Geometry Nodes identifiers and the gotchas around them. Use **only** identifiers you can confirm here or in the API docs — hallucinated names are the #1 cause of `RuntimeError` in generated scripts.

**Verification basis:** `docs.blender.org/api/current` per-node pages and the Blender Manual GN node index, cross-checked for Blender 4.5 LTS. Where a node changed across versions, it's flagged.

> How to confirm an identifier yourself: in Blender, add the node in the editor, then in the Python console check `bpy.context.active_node.bl_idname`. That string is what `nodes.new(...)` wants.

---

## Naming conventions (why some nodes are "Shader…")

- Most geometry nodes are `GeometryNode…`.
- **Math/vector/utility** nodes are shared with the shader system and keep the `ShaderNode…` prefix **even inside a Geometry Nodes tree**: `ShaderNodeMath`, `ShaderNodeVectorMath`, `ShaderNodeCombineXYZ`, `ShaderNodeSeparateXYZ`, `ShaderNodeMapRange`, `ShaderNodeClamp`, `ShaderNodeMix` (newer mix), and the value/color inputs. This is expected, not a bug.
- Group infrastructure uses `Node…`: `NodeGroupInput`, `NodeGroupOutput`, `NodeFrame`, `NodeReroute`.
- There is **no** `FunctionNode` for Combine/Separate XYZ. (Some boolean/comparison utilities do exist as `FunctionNode…`, e.g. `FunctionNodeBooleanMath`, `FunctionNodeCompare`, `FunctionNodeRandomValue` — verify before using.)

---

## Mesh primitives
| Identifier | Makes | Key inputs |
|---|---|---|
| `GeometryNodeMeshCube` | box | Size (Vector), Vertices X/Y/Z |
| `GeometryNodeMeshGrid` | grid/plane | Size X, Size Y, Vertices X, Vertices Y |
| `GeometryNodeMeshCylinder` | cylinder | Vertices, Radius, Depth |
| `GeometryNodeMeshLine` | line of points | Count, Start Location, Offset; mode `OFFSET`/`END_POINTS` |
| `GeometryNodeMeshUVSphere` | uv sphere | Segments, Rings, Radius |
| `GeometryNodeMeshCircle` | circle | Vertices, Radius |

## Transform / position
| Identifier | Does | Notes |
|---|---|---|
| `GeometryNodeTransform` | translate/rotate/scale geometry | **NOT** "TransformGeometry"; inputs Translation, Rotation, Scale |
| `GeometryNodeSetPosition` | move points by a field | Domain-aware; Position/Offset inputs |

## Instancing
| Identifier | Does | Notes |
|---|---|---|
| `GeometryNodeInstanceOnPoints` | place instances on points | Points, Instance, Selection, Rotation, Scale |
| `GeometryNodeRealizeInstances` | bake instances to real mesh | Use late/only if required |
| `GeometryNodeMeshToPoints` | mesh verts → points | Points output |
| `GeometryNodeDistributePointsOnFaces` | scatter points on faces | Density/Count, Seed; Poisson option |
| `GeometryNodeInstanceOnEdges` | (newer) instance on edges | verify availability on your version |

## Bring in external geometry
| Identifier | Does | Notes |
|---|---|---|
| `GeometryNodeObjectInfo` | pull one object's geometry | `transform_space` `'ORIGINAL'`/`'RELATIVE'` |
| `GeometryNodeCollectionInfo` | pull a collection | separate-children option for variety |

## Combine / utility geometry
| Identifier | Does | Notes |
|---|---|---|
| `GeometryNodeJoinGeometry` | merge streams | multi-input; preserves instances |
| `GeometryNodeSetMaterial` | assign material | Geometry, Selection, Material |
| `GeometryNodeBoundBox` | bounding box | Bounding Box / Min / Max |
| `GeometryNodeSwitch` | choose A/B | set `input_type` (e.g. `'GEOMETRY'`); socket names vary by version |
| `GeometryNodeCaptureAttribute` | freeze a field | domain-aware; structure changed across 4.x — verify sockets |
| `GeometryNodeSeparateGeometry` | split by selection | Selection, Domain |
| `GeometryNodeMergeByDistance` | weld close verts/points | Distance |

## Group infrastructure
| Identifier | Does |
|---|---|
| `NodeGroupInput` | exposes the group's inputs |
| `NodeGroupOutput` | receives the group's outputs |
| `GeometryNodeGroup` | an instance of another group (set `.node_tree`) |
| `NodeFrame` | visual cluster/label |
| `NodeReroute` | tidy a wire |

## Utility (Shader namespace, used in GN)
| Identifier | Does | Notes |
|---|---|---|
| `ShaderNodeCombineXYZ` | 3 floats → vector | inputs X, Y, Z → Vector |
| `ShaderNodeSeparateXYZ` | vector → 3 floats | |
| `ShaderNodeMath` | scalar math | `operation` attr (`'MULTIPLY'`, `'ADD'`, …) |
| `ShaderNodeVectorMath` | vector math | `operation` attr |
| `ShaderNodeMapRange` | remap a value | clamp option |
| `ShaderNodeClamp` | clamp a value | |
| `ShaderNodeValue` | a constant float | output "Value" |

## Function utilities (verify before use)
| Identifier | Does |
|---|---|
| `FunctionNodeRandomValue` | random per element | 
| `FunctionNodeBooleanMath` | AND/OR/NOT etc. |
| `FunctionNodeCompare` | comparisons |
| `FunctionNodeAlignEulerToVector` | orient instances along a direction |
| `FunctionNodeInputVector` / `FunctionNodeInputInt` | typed constants |

---

## Socket base types (for `interface.new_socket`)
`NodeSocketGeometry`, `NodeSocketFloat`, `NodeSocketVector`, `NodeSocketInt`, `NodeSocketBool`, `NodeSocketColor`, `NodeSocketString`, `NodeSocketObject`, `NodeSocketCollection`, `NodeSocketMaterial`, `NodeSocketImage`, `NodeSocketMenu`, `NodeSocketTexture`, `NodeSocketRotation` (newer).

**Subtypes are set after creation** (`sock.subtype = …`), never passed as `socket_type`:
- Float: `'NONE'`, `'DISTANCE'`, `'FACTOR'`, `'ANGLE'`, `'PERCENTAGE'`, `'TIME'`, `'TIME_ABSOLUTE'`, `'WAVELENGTH'`.
- Vector: `'NONE'`, `'TRANSLATION'`, `'XYZ'`, `'DIRECTION'`, `'VELOCITY'`, `'ACCELERATION'`, `'EULER'`.

---

## Common socket names (by node, as referenced in Python)
- Mesh Cube → output **"Mesh"**; input **"Size"** (Vector).
- Mesh Grid → output **"Mesh"**; inputs **"Size X"**, **"Size Y"**, **"Vertices X"**, **"Vertices Y"**.
- Mesh Line → output **"Mesh"**; inputs **"Count"**, **"Start Location"**, **"Offset"**.
- Mesh to Points → output **"Points"**; input **"Mesh"**.
- Instance on Points → output **"Instances"**; inputs **"Points"**, **"Instance"**, **"Rotation"**, **"Scale"**, **"Selection"**.
- Object Info → output **"Geometry"** (+ Location/Rotation/Scale); input **"Object"**; property `transform_space`.
- Set Material → input/output **"Geometry"**; input **"Material"**.
- Join Geometry → input/output **"Geometry"** (input is multi).
- Combine XYZ → inputs **"X"/"Y"/"Z"**; output **"Vector"**.
- Group Output → input **"Geometry"** (whatever you exposed).

> Socket names occasionally change between versions (notably around Capture Attribute and Switch). If a `KeyError` hits on a socket name, open the node in the UI on your Blender version and read the exact name, or index by integer.

---

## The short "don't get burned" list
- `GeometryNodeTransform`, not "TransformGeometry".
- `ShaderNodeCombineXYZ`, not "FunctionNodeCombineXYZ".
- Create sockets with **base** types; set subtype after.
- Mesh Cube outputs **"Mesh"**, not "Geometry".
- `links.new(output, input)` — output first.
- Confirm `GeometryNodeSwitch` / `GeometryNodeCaptureAttribute` socket names on your version.
