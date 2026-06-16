# Blender AI Geometry Nodes Context Pack

A drop-in context pack that teaches an AI assistant (Claude, Cursor, ChatGPT Projects, etc.) to write **correct, runnable Blender Python scripts** that build **clean, modular, editable procedural Geometry Nodes systems**.

It is **general-purpose**. The worked vocabulary (boards, legs, shelves, braces, hardware, materials) composes into benches, tables, shelving, crates, fences, planters, racks — anything rectilinear and parametric. Nothing here is locked to a single object.

## What problem this solves

AI-generated Geometry Nodes setups tend to become **one giant flat node tree**: primitive, inefficient, badly named, full of hardcoded numbers, and impossible to edit afterward. This pack pushes the AI toward the opposite: small reusable node groups, clean naming, instancing instead of realized geometry, exposed parameters in the modifier, idempotent (safely rerunnable) scripts, and documented helper functions.

## How to use it (in 30 seconds)

1. Drop this whole folder into your project (e.g. a Cursor workspace, or a Claude Project's files).
2. Open `00_START_HERE.md` and pick a **context bundle** (Minimal / Standard / Full) for your task.
3. Tell the AI what to build (e.g. *"Make a procedural workbench: length 1.8 m, 3 shelves, square steel legs, casters"*).
4. The AI writes a Blender Python script. **Paste it into Blender's Text Editor and press Run** (Alt+P).
5. If there's an error or it looks wrong, paste the traceback or a viewport screenshot back to the AI; it patches the script.

## Version anchor

Everything targets **Blender 4.5 LTS** (the recommended stable base, supported until July 2027) and explicitly handles **Blender 5.0+** differences. The two version traps this pack guards against:

- **Blender 4.0** changed how node-group sockets are created (`node_group.inputs.new()` → `node_group.interface.new_socket()`).
- **Blender 5.0** changed how exposed parameter *values* are set on the modifier (`modifier["id"]` → `modifier.properties.inputs[id].value`).

See `references/version_notes.md` for the full timeline and `04_BLENDER_PYTHON_NODE_TREE_GUIDE.md` for the correct current API.

## What's in here

```
blender_ai_geometry_nodes_context_pack/
  README.md                     <- you are here
  00_START_HERE.md              <- which files to give the AI, and context bundles
  01_RESEARCH_SUMMARY.md        <- findings & conclusions behind this pack
  02_RESOURCE_DATABASE.md       <- reviewed/scored sources (Markdown table)
  03_GEOMETRY_NODES_MENTAL_MODEL.md
  04_BLENDER_PYTHON_NODE_TREE_GUIDE.md
  05_NODE_GROUP_ARCHITECTURE_GUIDE.md
  06_PROCEDURAL_MODELING_PATTERNS.md
  07_ASSET_BASED_WORKFLOW.md
  08_PROCEDURAL_GENERATOR_ARCHITECTURE.md   <- general generator blueprint
  09_CLAUDE_SCRIPTING_WORKFLOW.md
  10_COMMON_FAILURE_MODES.md
  11_COMPACT_CONTEXT_PACK.md    <- the single best copy-paste file for quick sessions
  examples/
    generator_script_template.py        <- recommended script structure (generic)
    geometry_nodes_helper_functions.py  <- minimal helper subset
    node_group_template.py              <- one clean reusable group, minimal
  reusable_components/
    README.md
    blender_python_helpers.py           <- canonical helper library (use this)
    geometry_nodes_node_group_library.py<- reusable node-group generators
    procedural_node_tree_recipes.md
    reusable_function_reference.md
    reusable_node_group_reference.md
    modification_guide.md
  references/
    resource_database.csv
    node_reference_summary.md
    version_notes.md
```

## Accuracy note

API signatures, node identifier strings, and version behavior in this pack were cross-checked against the official Blender Python API (`docs.blender.org/api/current`), the Blender Manual, and official release notes. Where something is runtime-dependent or version-specific, it is flagged inline rather than asserted as universal. The pack deliberately avoids inventing node names — a list of *verified* identifiers is in `references/node_reference_summary.md`. If the AI needs an identifier not on that list, it should confirm it in the API docs (or read it from a node created in the UI) rather than guess.
