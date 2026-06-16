# 00 — START HERE

This file tells you (and the AI) **which files to load** for a given task, and the **prompt** to send with them. Loading the whole pack every time wastes context; use the smallest bundle that fits.

---

## The three context bundles

### 🟢 Minimal Context — quick tasks, tight context window

**Use when:** you want a single procedural object with known parameters and you've used this pack before.

**Include:**
- `00_START_HERE.md` (this file)
- `11_COMPACT_CONTEXT_PACK.md` — the condensed everything-you-need file
- the relevant spec, if you wrote one (e.g. a short paragraph describing the object)

**Prompt to accompany it:**
> Using the rules and helper API in `11_COMPACT_CONTEXT_PACK.md`, write one runnable, idempotent Blender 4.5 Python script that builds **[describe the object + parameters]**. Use reusable nested node groups, expose every parameter in the modifier, instance repeated hardware, and make it safe to rerun. Output only the script.

**What to drop if context is still tight:** the spec paragraph can be inlined into the prompt; everything else in Minimal is already essential.

---

### 🟡 Standard Context — most procedural scripting sessions

**Use when:** building a non-trivial generator, or you want the AI reasoning about architecture, not just emitting code.

**Include:**
- `00_START_HERE.md`
- `04_BLENDER_PYTHON_NODE_TREE_GUIDE.md` — correct current API + version branching
- `05_NODE_GROUP_ARCHITECTURE_GUIDE.md` — how to avoid flat trees
- `06_PROCEDURAL_MODELING_PATTERNS.md` — arraying, instancing, placement recipes
- `09_CLAUDE_SCRIPTING_WORKFLOW.md` — the plan→script→revise loop
- `10_COMMON_FAILURE_MODES.md` — what to avoid
- `reusable_components/reusable_function_reference.md`
- `reusable_components/reusable_node_group_reference.md`
- the relevant spec

**Prompt to accompany it:**
> Follow the workflow in `09_CLAUDE_SCRIPTING_WORKFLOW.md`. First give me a short plan (parameters, sub-group hierarchy, asset list). Then write one runnable, idempotent Blender 4.5 Python script (5.0+ aware) using the helper library and node-group conventions in this pack. Avoid every item in `10_COMMON_FAILURE_MODES.md`. Build: **[describe the object + parameters]**.

**What to drop if context is tight:** `06` and `10` can be dropped first (their essentials are summarized in `11`). Keep `04`, `05`, and the two reference files — those carry the API correctness and architecture.

---

### 🔴 Full Context — major setup, debugging, or component design

**Use when:** designing new reusable components, debugging a stubborn version issue, or doing architecture work that will be reused across many objects.

**Include:** the entire folder, especially:
- everything in Standard, plus
- `03_GEOMETRY_NODES_MENTAL_MODEL.md`
- `07_ASSET_BASED_WORKFLOW.md`
- `08_PROCEDURAL_GENERATOR_ARCHITECTURE.md`
- the full `reusable_components/` library (both `.py` files + all reference `.md`)
- `references/` (node summary, version notes, resource CSV)

**Prompt to accompany it:**
> You have the full context pack. Use `08_PROCEDURAL_GENERATOR_ARCHITECTURE.md` as the blueprint and the `reusable_components/` library as the building blocks. Design/extend the reusable groups as needed (documenting any new ones in the matching reference file), then produce the generator script. Branch on `bpy.app.version` for 4.x vs 5.0+.

---

## Quick decision guide

| Your task | Bundle |
|---|---|
| "Make me a workbench with these dims" (you know the pack) | 🟢 Minimal |
| "Build a parametric shelving generator with style variants" | 🟡 Standard |
| "Design a reusable component library / debug a 5.0 API error / architect a system" | 🔴 Full |

## The one rule that matters most

**Construction happens in scripts, not in MCP.** Have the AI write a Blender Python script you paste and run. Use Blender MCP (`ahujasid/blender-mcp`) only for *inspection* (scene info, screenshots) and *small edits* — never to author the whole node tree. Reasons and the full loop are in `09_CLAUDE_SCRIPTING_WORKFLOW.md`.
