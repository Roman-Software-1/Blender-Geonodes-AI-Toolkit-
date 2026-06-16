# 09 — Claude Scripting Workflow

The recommended way to actually use an AI to build these systems, and why script-first beats MCP-first.

---

## The default workflow (use this)

**Hybrid, script-first:**

1. **Plan.** The AI restates the target, lists parameters, sketches the sub-group hierarchy, and names the assets it'll instance. (Short — a few lines, not an essay.)
2. **Define.** Parameters (names, types, defaults, min/max, panels), reusable functions it'll use, reusable node groups it'll build/reuse, and the asset strategy.
3. **Write one runnable script.** Idempotent, version-guarded (`bpy.app.version`), using the helper library and verified identifiers. Single file, pasteable.
4. **Run manually.** You paste it into Blender's **Text Editor** and press **Run Script** (Alt+P). 
5. **Revise from feedback.** You report the traceback, or paste a viewport screenshot, or describe what's wrong. The AI patches the script and you rerun (safe, because it's idempotent).
6. **Optional MCP.** Use `ahujasid/blender-mcp` for *inspection* (`get_scene_info`, `get_object_info`, `get_viewport_screenshot`) and *small edits* (`execute_code`) — not to author the node tree.

This is the loop the rest of the pack is built to support.

---

## Why not MCP-first?

Blender MCP is genuinely useful, but for **building Geometry Nodes** it's the wrong primary tool:

- **GN through MCP is brittle and version-sensitive.** Independent reviews report that node-based workflows (Geometry Nodes, complex materials, compositor) are the weak spot, precisely because the API shifts between Blender versions and the model's assumptions may not match the running build. A script you can read and rerun is far more reliable than commands fired blind.
- **Code is more editable.** Research on LLM 3D generation finds that representing the asset as *code* yields more modular, editable results than single-shot MCP generation. A script is versionable, diffable, and reusable; an MCP session is ephemeral.
- **Scripts survive flakiness.** The MCP server's own README documents timeout/first-command issues; a pasteable script doesn't depend on a live socket connection holding up.
- **Security.** MCP's `execute_code` runs arbitrary unsandboxed Python in Blender. Fine for your own inspection; not something to lean on as the main build mechanism.

**Where MCP shines:** *seeing* the result (screenshots back to the AI), reading scene/object state for debugging, pulling assets (PolyHaven/Sketchfab/Hyper3D), and applying a quick one-off edit. Use it there.

---

## Comparison table

| | Direct MCP control | Script the user runs (recommended core) | Hybrid (recommended overall) |
|---|---|---|---|
| Reliability for GN construction | Low (brittle, version-sensitive) | High | High |
| Editability of result | Low (ephemeral) | High (code) | High |
| Iteration speed | Fast but fragile | Fast, robust | Fast + good visibility |
| Inspection / screenshots | Strong | None on its own | Strong (via MCP) |
| Dependency | Live MCP connection | None (just paste) | MCP optional |
| Best for | Looking, small edits, assets | Building the system | Building + seeing |

---

## What a good AI turn looks like

> **Plan:** Workbench. Params: Length, Depth, Height, Top Board Count, Shelf Count, Leg Style (menu), Add Casters (bool), Wood/Metal materials. Hierarchy: `GN_Workbench` ⊃ {`GN_TopArray`→`GN_Board`, `GN_CornerPoints`→`GN_LegSet`, `GN_ShelfArray`→`GN_Board`, `GN_Brace`, `GN_HardwareScatter` (casters)}. Assets: caster object (instanced).
>
> **Script:** *(one idempotent, version-guarded file using the helper library)*
>
> **Run it (Alt+P in the Text Editor) and tell me the traceback or send a screenshot if anything's off.**

---

## Prompts that work well

- *"Plan first, then give me one idempotent Blender 4.5 script (5.0+ aware). Use the pack's helper library and avoid everything in `10_COMMON_FAILURE_MODES.md`."*
- After an error: *"Here's the traceback: `…`. Patch the script; keep it idempotent."*
- After running: *"[screenshot] The legs are floating above the floor. Fix the leg origin/placement."*
- For inspection via MCP: *"Use MCP to read the object's dimensions and the modifier's input values, then tell me what to change."*

---

## Practical tips

- Keep the **PARAMS dict** at the top of the script so you can tweak values without re-prompting.
- Rerun freely — idempotency means no cleanup needed between runs.
- If a graph gets genuinely complex, ask the AI to **build it in the UI mentally and use NodeToPython conventions**, or hand-author smaller sub-groups and compose them.
- Save the working script in your project; it *is* the reusable artifact.
