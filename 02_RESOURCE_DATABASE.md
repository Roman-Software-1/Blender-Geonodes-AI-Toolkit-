# 02 — Resource Database

Reviewed sources, scored 1–5 for usefulness to **this** workflow (AI-assisted Blender Python that builds clean, modular Geometry Nodes systems).

**Scoring rubric:** 1 = minimal / outdated / tangential · 2 = limited · 3 = moderately useful (reliable but incomplete) · 4 = highly useful (practical, accurate, directly applicable) · 5 = essential reference (authoritative, current, deeply relevant).

A CSV version of this table is at `references/resource_database.csv`.

| # | Title | URL | Type | Topic | Version | Score | Justification | Python GN trees? | Reusable fns/groups? | How AI should use it |
|---|-------|-----|------|-------|---------|-------|---------------|------------------|----------------------|----------------------|
| 1 | Blender Python API — NodeTreeInterface | https://docs.blender.org/api/current/bpy.types.NodeTreeInterface.html | Official docs | Socket/panel interface API | 4.0–5.x | 5 | Authoritative `new_socket`/`new_panel`/`move`/`items_tree` signatures | Yes | Yes | Source of truth for socket/panel API |
| 2 | Blender Python API — NodesModifier | https://docs.blender.org/api/current/bpy.types.NodesModifier.html | Official docs | Modifier `.node_group`, bakes | 4.x–5.x | 5 | Confirms `modifier.node_group` assignment | Yes | Partial | Confirm modifier wiring |
| 3 | Blender Python API — NodeTreeInterfaceSocket | https://docs.blender.org/api/current/bpy.types.NodeTreeInterfaceSocket.html | Official docs | Socket subtypes, properties | current | 4 | Enumerates subtype classes; `single_value` deprecation note | Yes | Yes | Subtype/property reference |
| 4 | Blender Python API — GeometryNodeInstanceOnPoints | https://docs.blender.org/api/current/bpy.types.GeometryNodeInstanceOnPoints.html | Official docs | Instancing node | current | 4 | Verifies identifier + socket names | Yes | Yes | Node identifier verification |
| 5 | Blender Manual — Geometry Nodes | https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html | Official manual | Fields/attributes/instances | current | 5 | Canonical mental model + node list | No | Yes | Mental-model file source |
| 6 | CGWire — Script Geometry Nodes with Python (2026) | https://blog.cg-wire.com/blender-scripting-geometry-nodes-2/ | Tutorial + repo | End-to-end scripted GN group | 4.x current | 5 | Best copyable current-API template; full instancing example | Yes | Yes | Primary script skeleton |
| 7 | Interplanety — Inputs/outputs in Blender 4.0 | https://b3d.interplanety.org/en/creating-inputs-and-outputs-for-node-groups-in-blender-4-0-using-the-python-api/ | Article | 4.0 interface break | 4.0+ | 4 | Clear pre/post-4.0 contrast; subtype caveat | Yes | Yes | Cite for version warning |
| 8 | Blender 4.0 Python API release notes | https://developer.blender.org/docs/release_notes/4.0/python_api/ | Official notes | 4.0 breaking changes | 4.0 | 5 | Documents removal of `inputs`/`outputs`, new interface API | Yes | Yes | Version-break authority |
| 9 | Blender 5.0 Python API release notes | https://developer.blender.org/docs/release_notes/5.0/python_api/ | Official notes | 5.0 breaking changes | 5.0 | 5 | Documents `modifier.properties.inputs.*`; node namespace renames | Yes | No | Branch logic for 5.0 |
| 10 | Geometry Nodes — Blender 5.0 release notes | https://developer.blender.org/docs/release_notes/5.0/geometry_nodes/ | Official notes | Bundles, closures, volume grids, new GN modifiers | 5.0 | 4 | Newer features to use "when appropriate" | Partial | Yes | Flag 5.0-only features |
| 11 | Geometry Nodes — Blender 4.5 LTS release notes | https://developer.blender.org/docs/release_notes/4.5/geometry_nodes/ | Official notes | 4.5 GN additions | 4.5 LTS | 4 | Anchor LTS feature set (import nodes, Format String) | Partial | Yes | Baseline feature set |
| 12 | Blender release notes index | https://developer.blender.org/docs/release_notes/ | Official | Version timeline | all | 4 | Confirms version/date anchors | No | No | Version anchoring |
| 13 | ahujasid/blender-mcp | https://github.com/ahujasid/blender-mcp | Repo + README | MCP server/addon | 4.x–5.x | 5 | Defines actual MCP tool surface + warnings | Via execute_code | No | MCP scope reference |
| 14 | Blender Lab — MCP Server | https://www.blender.org/lab/mcp-server/ | Official project | Inspection/QA MCP use | 4.2+ | 4 | Frames MCP for inspection/analysis | Via code | No | MCP-for-inspection rationale |
| 15 | MindStudio — Claude + Blender MCP review | https://www.mindstudio.ai/blog/claude-blender-mcp-real-world-performance | Review | MCP honest limits | 4.x/5.x | 3 | States GN via MCP is brittle, version-sensitive | No | No | MCP limitation evidence |
| 16 | Infinigen | https://github.com/princeton-vl/infinigen | Repo + papers | Procedural generators + transpiler | 3.x–4.x | 4 | Real reusable parameterized generators; helper style | Yes | Yes | Architecture exemplar |
| 17 | NodeToPython | https://github.com/BrendanParmer/NodeToPython | Add-on | Node-group → Python | 4.2–5.1 | 4 | Round-trip clean code generation | Yes | Yes | Design-in-UI → export escape hatch |
| 18 | geometry-script | https://carson-katri.github.io/geometry-script/ | DSL library | High-level GN scripting | varies | 3 | Elegant but adds a dependency/abstraction | Yes | Yes | Inspiration only |
| 19 | geonodes | https://github.com/al1brn/geonodes | DSL library | High-level GN scripting | 4.x | 3 | Pythonic GN; dependency | Yes | Yes | Inspiration only |
| 20 | Richard Yot — GN Cheat Sheet | https://richardyot.com/geometry-nodes-cheat-sheet | PDF/infographic | Socket colors, fields, domains | 4.x | 4 | Best visual socket-language reference | No | No | Mental-model visual |
| 21 | Artisticrender — GN fundamentals guide | https://artisticrender.com/blender-geometry-nodes-fundamentals-guide/ | Tutorial | Fields/attributes deep dive | 4.x | 4 | Clear field/attribute/data-flow explanation | No | Partial | Mental-model prose |
| 22 | MipMap — Manipulate Data in Geometry Nodes | https://mipmap.substack.com/p/manipulate-data-in-geometry-nodes | Article | Attributes/fields/instances | 4.x | 3 | Good capture-attribute/instancing intuition | No | Partial | Mental-model prose |
| 23 | Blender Artists — move socket into panel (4.0 Python) | https://blenderartists.org/t/how-to-move-a-socket-into-a-panel-in-the-nodetree-in-blender-4-0-python/1509176 | Forum | Panels + socket organization | 4.0+ | 3 | Working `new_panel`/`move_to_parent`/`items_tree` snippet | Yes | Yes | Panel organization |
| 24 | MeshLogic — Eliminate duplicate node groups | https://meshlogic.github.io/posts/blender/scripting/eliminate-material-duplicates/ | Article + script | De-dup / idempotency | concept | 3 | Pattern for cleaning `.001` duplicates | Yes | Yes | Idempotency hygiene |
| 25 | developer.blender.org issue T103150 | https://developer.blender.org/T103150 | Bug tracker | `inputs` removal in 4.0 | 4.0 | 3 | Confirms removal + new_socket workaround | Yes | No | Version-error evidence |
| 26 | LL3M (arXiv 2508.08228) | https://arxiv.org/html/2508.08228v1 | Paper | LLM code-based 3D vs MCP | 2025 | 3 | Evidence code-gen > MCP for editability | Yes | Yes | Workflow justification |

## Reading the scores

- **5s** are the load-bearing sources: the official API/manual/release notes and the one excellent current-API tutorial (CGWire) plus the MCP repo. Treat these as ground truth.
- **4s** are highly useful but narrower — cheat sheets, fundamentals tutorials, the architecture exemplars, the version-specific notes.
- **3s** are context or evidence: forum snippets, the de-dup pattern, MCP-limitation reviews, the academic argument. Useful, but supplement rather than rely.

## Honest count

This is **26 deduplicated, genuinely useful sources** — not 100+. The brief allowed for fewer if that's the honest number, and it is. The space is dominated by a handful of authoritative references plus a few high-quality secondary ones; padding the list with redundant tutorials would lower its signal. The pack's value is in *synthesizing* these correctly, not in length.
