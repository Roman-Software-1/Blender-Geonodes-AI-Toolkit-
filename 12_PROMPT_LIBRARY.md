# 12 — Prompt Library

Copy-paste prompts for the common tasks you'll run with this pack, plus a one-page checklist for promoting working components back into the library. Adapt the bracketed parts.

> Usage note: in Cursor, attach files with `@filename`. Attach the bundle the task needs (see `00_START_HERE.md`); don't assume the AI reads all 26 files on its own.

---

## A. Build a new procedural object

**Attach (Standard bundle):** `@00_START_HERE.md` `@04_BLENDER_PYTHON_NODE_TREE_GUIDE.md` `@05_NODE_GROUP_ARCHITECTURE_GUIDE.md` `@06_PROCEDURAL_MODELING_PATTERNS.md` `@09_CLAUDE_SCRIPTING_WORKFLOW.md` `@10_COMMON_FAILURE_MODES.md` `@reusable_function_reference.md` `@reusable_node_group_reference.md`

> Following the workflow in `09`, first give me a short plan (parameters, sub-group hierarchy, asset list). Then write ONE runnable, idempotent Blender 4.5 Python script (5.0+ aware) that builds **[object + parameters, e.g. "a workbench: length 1.8 m, depth 0.6 m, height 0.9 m, 3 shelves, square steel legs, casters at the feet, wood top + metal legs"]**. Use the helper library and node-group builders from the pack, expose every parameter in the modifier (organized into panels), instance the hardware, and make it safe to rerun. Avoid every item in `10`. Output only the script.

Then: paste into Blender's Text Editor → **Run (Alt+P)**.

---

## B. Quick build (tight context)

**Attach:** `@11_COMPACT_CONTEXT_PACK.md`

> Using the rules and helper API in `11_COMPACT_CONTEXT_PACK.md`, write one runnable, idempotent Blender 4.5 Python script that builds **[object + parameters]**. Reusable nested groups, all parameters exposed, hardware instanced, safe to rerun. Output only the script.

---

## C. Debug an error

**Attach:** the script file (`@your_script.py`) `@10_COMMON_FAILURE_MODES.md` `@references/version_notes.md`

> Running this in Blender **[version]** gave this traceback:
> ```
> [paste full traceback]
> ```
> Diagnose it against `10_COMMON_FAILURE_MODES.md` and `version_notes.md`, then patch the script. Keep it idempotent and version-correct. Output the full corrected script.

---

## D. Fix something that ran but looks wrong

**Attach:** the script file `@06_PROCEDURAL_MODELING_PATTERNS.md` `@07_ASSET_BASED_WORKFLOW.md`

> The script ran but **[describe: "the legs float above the floor" / "casters are huge" / "shelves are evenly spaced but the top one clips the surface"]**. Here's a viewport screenshot: **[attach image]**. Identify the cause (check asset origin/scale and placement per `07`, and the relevant pattern in `06`) and patch the script. Output the full corrected script.

---

## E. Add a parameter or feature to an existing object

**Attach:** the script file `@reusable_components/modification_guide.md`

> Add **[e.g. "a Back Panel toggle (Bool) and a Drawer Count (Int)"]** to this generator, following `modification_guide.md`. Expose the new parameters in the modifier (sensible default/min/max, correct panel), gate optional geometry behind a Switch, keep it idempotent and version-correct, and don't duplicate part logic. Output the full updated script.

---

## F. Promote a working component into the library

**Attach:** the script that contains the new component `@reusable_components/geometry_nodes_node_group_library.py` `@reusable_components/reusable_node_group_reference.md` `@reusable_components/modification_guide.md`

> The group **[e.g. `make_pegboard_group`]** in this script works and I want it permanent. Following `modification_guide.md`, **first propose the change and wait for my approval — do not edit the library yet.** Show me:
> - the component name, the target file, and a one-line purpose;
> - its exposed inputs/outputs and which atomic groups/helpers it reuses;
> - the full builder function you'd add (matching the existing style), and the reference-doc entry you'd write;
> - why it belongs in the library.
> Then ask for explicit permission. Once I confirm, add the builder to `geometry_nodes_node_group_library.py`, document it in `reusable_node_group_reference.md` (and `procedural_node_tree_recipes.md` / `reusable_function_reference.md` if applicable), keep it idempotent and version-correct, and confirm the Python still parses.

**The approval gate is required** — see the "Library update approval gate" section below.

Standing instruction you can paste once per project:
> When you create a reusable group or helper that works and think it belongs in the library, do NOT edit `reusable_components/` directly. First propose it — name, target file, exposed inputs/outputs, the exact function, the reference-doc entry, and why — then ask for my explicit permission and wait. Only after I confirm, add and document it following `modification_guide.md`, keeping everything idempotent and version-correct. One-off components inside a working script don't need approval; writing into the library always does.

---

## Library update approval gate

The `reusable_components/` files are your source-of-truth library. The AI must **never edit them silently.** Before adding to or changing `geometry_nodes_node_group_library.py`, `blender_python_helpers.py`, or their reference docs, it must:

1. **Stop and propose** — no edits yet.
2. **Specify exactly what it will push:** component name, target file, one-line purpose, exposed inputs/outputs, and the atomics/helpers it reuses.
3. **Show the full function (or diff)** plus the reference-doc entry it would add.
4. **Justify** why it belongs in the library.
5. **Ask for explicit permission and wait.** Proceed only on a clear "yes"; otherwise leave the library untouched.

This is also enforced by the Cursor rule in `.cursor/rules/blender-geometry-nodes.mdc`, so it applies automatically in Cursor.

---

## G. Inspect / verify in Blender via MCP

**Use only for looking, not building.** Requires `ahujasid/blender-mcp` connected.

> Use the Blender MCP connection to read the scene: call `get_scene_info`, then `get_object_info` on **[GEN-Workbench]**, and take a `get_viewport_screenshot`. Report the object's dimensions and the modifier's current input values, and tell me what to change in the script — don't modify the node tree through MCP.

---

## H. Design a complex graph via the UI escape hatch

**Attach:** `@04_BLENDER_PYTHON_NODE_TREE_GUIDE.md`

> This graph is fiddly to hand-author. Outline how I'd build it once in the Blender UI and export it with NodeToPython (4.2–5.1), then show me how to clean the export into a reusable `make_*_group` function matching this pack's style and conventions.

---

## Library Contribution Checklist (one page)

Before considering a new component "in the library":

- [ ] **Proposed and approved.** Showed the user the component (name, target file, purpose, inputs/outputs, full function, reference-doc entry, justification) and got explicit permission before editing any `reusable_components/` file.
- [ ] **Builder added** to `geometry_nodes_node_group_library.py` (or helper to `blender_python_helpers.py`), matching existing style.
- [ ] **Idempotent:** get-or-create + clear; reran twice with no `.001` duplication.
- [ ] **Reuses atomics:** instances `GN_Board` etc. instead of re-creating primitives.
- [ ] **Parameters exposed** with sensible default/min/max, base socket types (subtype set after), organized in panels where relevant.
- [ ] **Version-correct:** `interface.new_socket` for sockets; modifier values via the version branch / `set_modifier_input`.
- [ ] **Verified identifiers only** (checked against `references/node_reference_summary.md` or the API).
- [ ] **Named & laid out:** group `GN_Role`, `node.label`s, frames; locations set.
- [ ] **Documented:** full entry in `reusable_node_group_reference.md` (and `reusable_function_reference.md` / `procedural_node_tree_recipes.md` if applicable).
- [ ] **Syntax-checked:** `python3 -c "import ast; ast.parse(open('reusable_components/geometry_nodes_node_group_library.py').read())"` passes.
- [ ] **Single source of truth:** no duplicated logic; if a clump appears twice, it was factored into its own sub-group.
