# 01 — Research Summary

This pack was assembled from a focused review of official Blender documentation, release notes, the Blender Python API, the `ahujasid/blender-mcp` project, high-quality tutorials, and several open-source code references. This file summarizes the findings that shaped the pack's design.

## Major conclusions

### 1. No existing resource is an AI-ready GN context pack
Good *human* references exist (the Blender Manual's Geometry Nodes section, cheat sheets, scripting tutorials) and good *code* references exist (Infinigen, NodeToPython, geometry-script, geonodes). But **nothing combines** a correct current-API node-tree guide + reusable-architecture patterns + idempotency + MCP guidance in one document aimed at an LLM. That combination is the gap this pack fills.

### 2. The Blender 4.0 interface-API break is the highest-frequency failure
Most LLM training data predates Blender 4.0, so models reflexively write `node_group.inputs.new('NodeSocketFloat', 'X')` — which raises `AttributeError: 'GeometryNodeTree' object has no attribute 'inputs'` on 4.0+. The correct current call is `node_tree.interface.new_socket(name, in_out, socket_type)`. This single mistake probably accounts for the majority of "the script doesn't run" reports.
*Sources:* Blender 4.0 Python API release notes (developer.blender.org/docs/release_notes/4.0/python_api/); developer.blender.org issue T103150; Interplanety's 4.0 interface walkthrough.

### 3. Blender 5.0 added a *second*, separate break — for modifier values
Setting an exposed parameter via `modifier["Socket_2"] = 5.0` (IDProperty style, valid in 4.x) is replaced in 5.0+ by `modifier.properties.inputs["Socket_2"].value = 5.0`. A script that runs on 4.5 can silently fail to set values on 5.0 unless it branches on `bpy.app.version`. The pack's `set_modifier_input()` helper handles this.
*Source:* Blender 5.0 Python API release notes (developer.blender.org/docs/release_notes/5.0/python_api/).

### 4. Node identifier strings must be verified, not guessed
A small set of identifiers trips up generated code repeatedly:
- The transform-geometry node is `GeometryNodeTransform` — **not** "TransformGeometry".
- Combine/Separate XYZ are `ShaderNodeCombineXYZ` / `ShaderNodeSeparateXYZ` — there is **no** `FunctionNodeCombineXYZ`. (Several math/vector utility nodes live in the Shader namespace even inside a Geometry tree.)
- `socket_type` for `new_socket` takes a **base** type (`'NodeSocketFloat'`), not a subtype (`'NodeSocketFloatDistance'`); set the subtype on the returned socket.
A verified list is in `references/node_reference_summary.md`.
*Sources:* docs.blender.org/api/current (per-node pages, e.g. GeometryNodeInstanceOnPoints, NodeTreeInterface, NodeTreeInterfaceSocket).

### 5. Blender MCP is a thin bridge for inspection, not a GN builder
`ahujasid/blender-mcp` exposes `get_scene_info`, `get_object_info`, `get_viewport_screenshot`, `execute_code` (arbitrary `bpy`), plus optional asset tools (PolyHaven/Sketchfab/Hyper3D). It is excellent for *looking at* a scene and running code, but building Geometry Nodes through it is brittle and version-sensitive, and its `execute_code` runs unsandboxed Python (a security consideration). Independent reviews and the official Blender Lab MCP framing both point to **inspection/QA**, not node-tree construction, as MCP's strong suit.
*Sources:* github.com/ahujasid/blender-mcp (README/tooling); blender.org/lab/mcp-server/; third-party reviews of Claude+Blender MCP.

### 6. Production patterns to imitate already exist
- **Infinigen** (princeton-vl/infinigen) builds large parametric generators by transpiling hand-built node graphs to Python, with a clean `new_node(... input_kwargs=..., attrs=...)` helper style and real parameterized examples. The pack's `new_node()` helper follows this shape, kept dependency-free.
- **NodeToPython** (BrendanParmer) round-trips any hand-built node group into legible Python — the practical "design in the UI, export clean code" path. Its README notes support spanning Blender 4.2–5.1.
These validate the pack's "small documented reusable groups" approach and offer an escape hatch (build in UI, export) when hand-coding a tricky graph.

### 7. Code-as-representation beats single-shot MCP for editability
Academic work (e.g. LL3M, arXiv 2508.08228) reframes 3D generation as code-writing precisely because it yields more modular, editable results than MCP-style single-shot generation. This is the core argument behind the pack's **script-first** workflow. (LL3M itself is a research prototype with a discontinued public server — cited for the design argument, not as a tool.)

## What this means for the pack

- **Anchor to 4.5 LTS, branch for 5.0+.** Stable base, explicit version guards.
- **Always use `interface.new_socket` and verified identifiers.** Encoded into the helper library so the AI can't easily regress to the 3.x API.
- **Make every script idempotent.** `get_or_create_*` + `clear_node_group` patterns prevent `.001` duplication on rerun — a problem almost no tutorial addresses.
- **Prefer nested reusable groups + instancing.** Encoded in the node-group library and architecture docs.
- **Treat MCP as inspection/debug only.** Codified in the workflow doc.

See `02_RESOURCE_DATABASE.md` for the scored source list and `references/version_notes.md` for the full version timeline.
