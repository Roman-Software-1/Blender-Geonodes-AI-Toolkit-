# Modification Guide

How to change and extend the reusable functions and node groups **without breaking the system**. Read this before refactoring. The recurring theme: preserve idempotency, keep things exposed and named, and never duplicate a source of truth.

---

## Golden rules (apply to every change)

0. **Get approval before touching the library.** Editing anything in `reusable_components/` is never silent. First **propose**: the component name, target file, one-line purpose, exposed inputs/outputs, the atomics/helpers it reuses, the full function (or diff), and the reference-doc entry — then explain why it belongs and **ask for explicit permission and wait.** Proceed only on a clear "yes." One-off components inside a working script don't need approval; writing into the library always does. (Enforced by `.cursor/rules/blender-geometry-nodes.mdc`.)
1. **Preserve rerunnability.** Any new datablock uses get-or-create; any rebuilt group is cleared first. If your change makes a second run produce `.001`, it's wrong.
2. **One source of truth per part.** Need a board somewhere new? Instance `GN_Board`. Don't paste a new cube clump. Change the part once, everywhere updates.
3. **Expose what varies.** New tunable value → new interface socket with default/min/max, in a sensible panel. Don't hardcode it inside a node.
4. **Document the change.** New helper → docstring in the file + entry in `reusable_function_reference.md`. New group → entry in `reusable_node_group_reference.md`. New pattern → `procedural_node_tree_recipes.md`.
5. **Keep names clean.** `GN_Role`, `GEN-Name`, `MAT-Name-Role`, `node.label`, Frames. A change that adds unnamed nodes is half-done.
6. **Stay version-correct.** Sockets via `interface.new_socket`; modifier values via the version branch. Never reintroduce `inputs.new` or bare `modifier["id"]`.

---

## Adding a parameter to a group

1. `expose_socket(tree, "New Param", 'INPUT', <base type>, default=…, min=…, subtype=…, parent_panel=…)`.
2. Wire it from the Group Input node to wherever it's used.
3. If it's on the **top** group and you push a default from `PARAMS`, add a line in `apply_params` (`set_modifier_input_by_name`).
4. Update the group's reference entry (inputs list) and the function's docstring if signature changed.
5. Rerun twice; confirm no duplication and the modifier shows the new field.

## Changing dimensions / defaults

- Change the socket `default_value`/`min_value`/`max_value`, not a buried constant.
- For real-world correctness keep metres; for stock sizes use the snap-to-stock pattern rather than free floats.
- Defaults should make the object look right *before* any tweaking.

## Swapping or adding an asset

- Reference assets through an exposed `NodeSocketObject`/`NodeSocketCollection`, never by hardcoding a name inside the group.
- Ensure the asset is real-world scale with transforms applied (scale 1.0) and origin where it should land (see `../07_ASSET_BASED_WORKFLOW.md`).
- To support variety, switch from Object Info to Collection Info and pick per point.

## Adding a style variant

- Add (or extend) a `Style` Menu socket on the top group.
- Drive a few internal `Menu Switch` choices from it (leg style, member sections, material pairing).
- Keep styles few and opinionated; they set defaults the user can still override.
- Don't fork the whole generator per style — one system, switched internally.

## Adding a new material

- `make_principled_material("MAT-Name-Role", …)` (idempotent).
- Expose a `NodeSocketMaterial` on the relevant group; default it to the new material on the instance (`inst.inputs["Material"].default_value = mat`).
- Assign via `GN_SetMaterial` or a Set Material node before joining streams.

## Extending an existing group (new internal feature)

- Build the feature with verified identifiers and explicit `location`s; cluster with a Frame.
- Gate optional features behind a Bool + `GeometryNodeSwitch (GEOMETRY)` so they stay part of the single editable system (don't add/remove nodes in Python per-run).
- Keep the single Geometry output; Join internal streams before output.
- If the feature is reused elsewhere, factor it into its **own** sub-group instead of duplicating.

## Adding a brand-new reusable group

1. Write a `make_<thing>_group(name=…, deps=None)` builder following the library's shape: get-or-create → clear → IO → expose sockets → body (verified ids) → links → return tree.
2. Reuse atomic groups (`GN_Board`, etc.) inside it rather than rebuilding primitives.
3. Add a full entry to `reusable_node_group_reference.md`.
4. Add a recipe to `procedural_node_tree_recipes.md` if it embodies a new pattern.

## Adding a new helper function

1. Keep it dependency-free `bpy`; match the existing docstring format (purpose/params/return/version/example/failure cases).
2. Add it to `reusable_function_reference.md`.
3. If it touches version-sensitive API, branch on `bpy.app.version` and say so in the docstring.

## Avoiding duplicate logic (the big one)

- Before writing nodes, ask: does a group already do this? If yes, instance it.
- If you find the same clump in two groups, extract it into a shared sub-group.
- The test: changing a behavior should require editing **one** place.

## Preserving readability

- Set `node.location`; use `auto_layout` only as a fallback.
- Frame + label clusters ("Legs", "Hardware", "Shelves").
- Organize modifier params into panels.
- Prefer several small comprehensible groups over one clever large one.

## A safe-change checklist

- [ ] For library edits: proposed the component and got explicit user approval first.
- [ ] Reran twice — no `.001`, one object/modifier/group set.
- [ ] New tunables exposed with sane default/min/max, in a panel.
- [ ] No duplicated part logic; reused existing groups.
- [ ] Version-correct API (interface sockets; modifier-value branch).
- [ ] Names/labels/frames in place.
- [ ] Docs updated (function/group/recipe reference).
- [ ] Object still looks right at default params.
