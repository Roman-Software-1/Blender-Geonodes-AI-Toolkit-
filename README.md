# Blender Geometry Nodes — AI Script Toolkit

An AI-ready context pack and reusable `bpy` helper library for generating **clean, idempotent, version-safe Blender Geometry Nodes systems** from Claude- (or any LLM-) authored Python scripts.

Point your AI assistant at this repo, describe the object you want, and get back a single rerunnable Blender script that builds a properly parameterized Geometry Nodes generator — instead of the version-broken, duplicate-spawning code LLMs usually produce.

---

## Why this exists

Good *human* references for Geometry Nodes exist (the Blender manual, cheat sheets, scripting tutorials), and good *code* references exist (Infinigen, NodeToPython, geometry-script). But nothing combined a **current-API node-tree guide + reusable-architecture patterns + idempotency + MCP guidance** in one document written for an LLM to consume.

That gap is the whole point of this toolkit. It bakes in the things that break most AI-generated Blender scripts so the assistant can't easily regress to them.

The two failure modes it's built to prevent:

- **The Blender 4.0 socket-interface break.** Pre-4.0 code calls `node_group.inputs.new(...)`, which now raises `AttributeError`. Much of an LLM's training data predates 4.0, so this error recurs constantly. The toolkit forces the correct `node_tree.interface.new_socket(...)` call.
- **The Blender 5.0 modifier-value break.** Modifier inputs moved from `modifier["id"]` IDProperties (4.x) to `modifier.properties.inputs.<id>.value` (5.0+). The helpers branch on `bpy.app.version` so scripts work across both.

Everything is anchored to **Blender 4.5 LTS** (supported until July 2027) as the safe default, with explicit 5.0+ branches.

---

## What you get

- **Idempotent scripts by default.** `get_or_create_*` and `clear_node_group` patterns mean you can rerun a script without spawning `Object.001`, `NodeGroup.001`, etc. — a problem almost no tutorial addresses.
- **Nested reusable node groups over flat trees.** A `Board` group reused by the top, shelves, and legs, rather than one giant graph.
- **Instancing over realizing**, and **every parameter exposed in the modifier** so you can tweak results in the UI without re-prompting.
- **A dependency-free helper library** (`new_node()`-style, modeled on Infinigen's patterns) and a library of ready-made node-group builders.
- **MCP used only for inspection** (scene info, screenshots, small edits) — never to author the node tree, where it's brittle and version-sensitive.

---

## Repo structure

```
.
├── 00_START_HERE.md          # Routing + Minimal/Standard/Full context bundles, each with a ready-to-use prompt
├── 01_RESEARCH_SUMMARY.md    # How the pack was assembled and the conclusions that shaped it
├── 02_RESOURCE_DATABASE.md   # 26 scored, deduplicated sources
├── 03_GEOMETRY_NODES_MENTAL_MODEL.md   # Fields, attributes, domains, instances
├── 04_PYTHON_NODE_TREE_API.md          # The current-API node-tree guide (interface.new_socket, verified identifiers)
├── 05_ARCHITECTURE.md                  # Reusable-group / sub-group system design
├── 06_MODELING_PATTERNS.md             # Common construction patterns
├── 07_ASSET_BASED_WORKFLOW.md          # When to import/instance assets instead of building geometry
├── 08_PROCEDURAL_GENERATOR_ARCHITECTURE.md   # The general generator blueprint
├── 09_CLAUDE_SCRIPTING_WORKFLOW.md     # The plan → script → run → patch loop
├── 10_COMMON_FAILURE_MODES.md          # The "do not do these" list
├── 11_COMPACT_CONTEXT_PACK.md          # The whole system condensed to one screen
│
├── reusable_components/
│   ├── blender_python_helpers.py               # Canonical helper library
│   ├── geometry_nodes_node_group_library.py    # 10 reusable group builders
│   └── *.md                                    # Reference docs for the above
│
├── examples/                 # Minimal helper subset, a single-group template, a generator skeleton
│
└── references/               # Resource CSV, verified node-identifier summary, version notes
```

> Adjust any filename above that doesn't exactly match your local copy — the numbering and contents are the source of truth.

The 10 reusable group builders cover: board, frame, corner points, leg set, shelf array, brace, hardware scatter, set-material, instance-distribute, and debug-bounds. A couple intentionally leave some exposed parameters unwired as clean skeletons; those spots are flagged in the reusable-group reference so the AI knows where to specialize.

---

## Quick start

### With Cursor (or any AI IDE)

1. Clone this repo into your workspace.
2. Open a chat with the relevant files in context. For most jobs, the **Standard** bundle is enough — see `00_START_HERE.md` for exactly which files to include.
3. Use a prompt like:

   > You have the Standard context bundle. Plan first, then give me one idempotent Blender 4.5 script (5.0+ aware) that builds **[your object + parameters]**. Use the helper library and the reusable node-group library. Avoid everything in `10_COMMON_FAILURE_MODES.md`.

### The build loop

```
Plan  →  AI writes one idempotent, version-guarded script
      →  Paste it into Blender's Text Editor and run (Alt+P)
      →  Paste back any traceback, or send a screenshot
      →  AI patches; rerun safely (no duplicates)
```

Keep the `PARAMS` dict at the top of the generated script so you can tweak values directly without re-prompting.

### Picking a context bundle

| Your task | Bundle |
|---|---|
| "Make me a workbench with these dims" (you know the pack) | 🟢 Minimal |
| "Build a parametric shelving generator with style variants" | 🟡 Standard |
| "Design a reusable component / debug a 5.0 API error / architect a system" | 🔴 Full |

---

## Using Blender MCP (optional)

If you have [`ahujasid/blender-mcp`](https://github.com/ahujasid/blender-mcp) connected, use it for what it's actually good at:

- Reading scene/object state and modifier input values for debugging
- Sending viewport screenshots back to the AI
- Pulling assets (PolyHaven / Sketchfab / Hyper3D)
- Quick one-off edits

**Do not** use it to build the node tree. Its `execute_code` runs unsandboxed Python, and node-tree construction through it is brittle across versions. Scripts are versionable, diffable, and survive connection flakiness; an MCP session is ephemeral.

---

## Version support

- **Primary target:** Blender 4.5 LTS
- **Branched for:** Blender 5.0+ (modifier-value API change handled in the helpers)
- Socket identifiers and node `bl_idname` strings are verified against `docs.blender.org/api/current`; runtime-dependent identifiers (e.g. `"Socket_2"`) are read back at runtime rather than hardcoded.

---

## Notes

- The resource database is 26 genuinely useful, deduplicated sources — not a padded list. The space is dominated by a handful of authoritative references, and the value here is in synthesizing them correctly.
- For organic / high-poly detail, route to sculpting or asset import — not Geometry Nodes scripting.
- If your scripts need to be handed to non-coders who tweak in the UI, consider round-tripping through NodeToPython instead of hand-written trees.
