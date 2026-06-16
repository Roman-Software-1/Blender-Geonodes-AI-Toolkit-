# Version Notes

Version-aware summary of the Blender Geometry Nodes + Python API changes that affect this workflow, with the dates that anchor the pack. The goal: write scripts that run on **4.5 LTS** and degrade gracefully on **5.0+**.

**Verification basis:** official Blender release notes (`developer.blender.org/docs/release_notes/`) and the API docs. Dates reflect blender.org's published release/LTS schedule.

---

## Version timeline (anchors)

| Version | Status / date | Relevance |
|---|---|---|
| 3.x | legacy | Pre-interface API era. Geometry Nodes existed and matured (fields landed in 3.0), but socket creation used `node_group.inputs/outputs.new()`. Most LLM training data lives here — hence the regressions. |
| **4.0** | Nov 2023 | **Breaking:** node-group sockets move to `node_tree.interface.*`; panels introduced; some Principled BSDF input renames. The single biggest source of "script won't run." |
| 4.1 / 4.2 | 2024 | Interface/panels stabilize; 4.2 is an LTS. NodeToPython supports this range upward. |
| 4.3 / 4.4 | 2024–2025 | Incremental GN node additions; API stable relative to 4.0 changes. |
| **4.5 LTS** | **Jul 15 2025** (supported to ~Jul 2027) | **This pack's anchor.** Stable, long-supported, modern interface API. Adds things like import geometry nodes and a Format String node. |
| **5.0** | **Nov 18 2025** | **Breaking:** setting modifier input *values* moves to `modifier.properties.inputs[id].value`. New GN features (bundles, closures, expanded volume/grid work, new modifier-type nodes). Some node namespace adjustments. |
| 5.1 | Mar 2026 | Current stable line at time of writing. Builds on 5.0 changes. |
| 5.2 LTS | beta around early 2026 | Next LTS in progress. |

(Exact patch dates aside, the two breaks at **4.0** and **5.0** are what your scripts must handle.)

---

## Break #1 — Node-group sockets (Blender 4.0)

**What changed:** `GeometryNodeTree` no longer has `.inputs` / `.outputs` collections for the group interface. The interface moved to a unified `node_tree.interface` API supporting sockets *and* panels.

```python
# <= 3.6
node_group.inputs.new('NodeSocketFloat', 'Length')
node_group.outputs.new('NodeSocketGeometry', 'Geometry')

# 4.0+  (4.1, 4.2, 4.3, 4.4, 4.5, 5.x)
node_group.interface.new_socket(name='Length', in_out='INPUT', socket_type='NodeSocketFloat')
node_group.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
```

**Symptom if you regress:** `AttributeError: 'GeometryNodeTree' object has no attribute 'inputs'`.
**Extra notes:**
- `socket_type` takes a **base** type; set subtypes after (`sock.subtype='DISTANCE'`).
- Panels: `interface.new_panel(...)`, `interface.move_to_parent(item, panel, index)`, iterate `interface.items_tree`.
- *Sources:* Blender 4.0 Python API release notes; issue T103150; Interplanety 4.0 walkthrough.

---

## Break #2 — Modifier input values (Blender 5.0)

**What changed:** exposed parameter values on a Geometry Nodes modifier are no longer set via IDProperty indexing; they're RNA properties under `.properties.inputs`.

```python
# 4.x
modifier["Socket_2"] = 1.5

# 5.0+
modifier.properties.inputs["Socket_2"].value = 1.5
```

**Branch:**
```python
ident = get_input_identifier(tree, "Length")     # read the identifier at runtime
if bpy.app.version >= (5, 0, 0):
    modifier.properties.inputs[ident].value = 1.5
else:
    modifier[ident] = 1.5
```

**Symptom if you regress:** on 5.0+, values silently don't apply, or you get an error indexing the modifier the old way.
**Extra notes:**
- Identifiers (`'Socket_2'`, …) are assigned by Blender; read them from the interface item rather than hardcoding.
- On 4.x, *attribute*-driven inputs use companion keys `mod["<id>_use_attribute"]` and `mod["<id>_attribute_name"]`.
- *Source:* Blender 5.0 Python API release notes.

---

## Per-version GN feature notes (use features conditionally)

- **4.5 LTS:** treat as the baseline feature set. Safe to assume the modern interface API, panels, menu sockets, and the standard node library described in `node_reference_summary.md`.
- **5.0+ only:** bundles and closures (passing grouped data / function-like values through sockets), expanded volume/grid tooling, and new modifier-type geometry nodes. **Don't** rely on these if the script must also run on 4.5 — gate them behind a `bpy.app.version >= (5,0,0)` check, or avoid them for cross-version scripts.
- **Nodes that shifted sockets across 4.x:** Capture Attribute and Switch saw structural/socket changes during the 4.x line. If you use them, confirm the socket names on the target version (open the node in the UI and read them) or index by integer.
- **Principled BSDF renames (4.0):** e.g. `"Subsurface"` → `"Subsurface Weight"`. Base Color / Roughness / Metallic names are stable.

---

## Practical cross-version policy for generated scripts

1. Put a guard at the top: `assert bpy.app.version >= (4,0,0)` and `IS_5 = bpy.app.version >= (5,0,0)`.
2. Always use `interface.new_socket` for sockets.
3. Always set modifier values through the version branch (or the helper `set_modifier_input`).
4. Stick to the verified node library; gate any 5.0-only node behind `IS_5`.
5. Verify Capture Attribute / Switch socket names on the running version if used.
6. Anchor to 4.5 LTS unless the user explicitly targets 5.x — it's the widest-compatibility, longest-supported choice.
