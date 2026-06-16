"""
blender_python_helpers.py
==========================
Dependency-free helper functions for building Geometry Nodes systems in Blender
with Python (bpy). Copy this whole file into a script, or paste the functions you
need. Everything here is plain `bpy` -- no external packages, no add-ons.

TARGET VERSION
--------------
Primary anchor: Blender 4.5 LTS (supported by blender.org until July 2027).
Also handles Blender 5.0+ where the API differs (see VERSION_NOTES below and the
`set_modifier_input` function, which branches on bpy.app.version).

THE TWO VERSION TRAPS THIS FILE PROTECTS YOU FROM
-------------------------------------------------
1. Node-group sockets (Blender 4.0 break):
   OLD (<=3.6, DO NOT USE):  node_group.inputs.new('NodeSocketFloat', 'X')
   NEW (4.0+, USED HERE):    node_group.interface.new_socket(name='X',
                                 in_out='INPUT', socket_type='NodeSocketFloat')
   Source: https://developer.blender.org/docs/release_notes/4.0/python_api/
           https://b3d.interplanety.org/en/creating-inputs-and-outputs-for-node-groups-in-blender-4-0-using-the-python-api/

2. Setting exposed parameter VALUES on the modifier (Blender 5.0 break):
   4.x:   modifier["Socket_2"] = 1.5          (IDProperty, keyed by identifier)
   5.0+:  modifier.properties.inputs["Socket_2"].value = 1.5   (RNA property)
   Source: https://developer.blender.org/docs/release_notes/5.0/python_api/

HOW TO USE
----------
    import bpy
    # (paste this file's functions above, or import it if on disk)

    tree, created = get_or_create_node_group("GN_MyThing")
    if created or True:                 # rebuild contents idempotently
        clear_node_group(tree)
        gin, gout = add_group_io(tree)
        expose_socket(tree, "Size", 'INPUT', 'NodeSocketFloat',
                      default=1.0, min=0.0, subtype='DISTANCE')
        expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')
        cube = new_node(tree, 'GeometryNodeMeshCube', location=(0, 0))
        link(tree, cube.outputs["Mesh"], gout.inputs["Geometry"])
        auto_layout(tree)

    obj = ensure_object("GEN-MyThing")
    mod = ensure_nodes_modifier(obj, "MyThing", tree)

All functions have docstrings stating purpose, params, return, version notes, and
common failure cases. See reusable_function_reference.md for the same info in prose.
"""

import bpy


# ----------------------------------------------------------------------------- #
# VERSION HELPERS
# ----------------------------------------------------------------------------- #

def blender_version():
    """Return Blender version as a (major, minor, patch) tuple.

    Use this to branch behaviour, e.g. `if blender_version() >= (5, 0, 0):`.
    Returns: tuple[int, int, int]
    """
    return bpy.app.version


def is_5_or_newer():
    """True on Blender 5.0+, False on 4.x. Used for the modifier-input API split."""
    return bpy.app.version >= (5, 0, 0)


# ----------------------------------------------------------------------------- #
# IDEMPOTENCY: GET-OR-CREATE  (prevents .001 / .002 duplication on rerun)
# ----------------------------------------------------------------------------- #

def get_or_create_node_group(name, tree_type='GeometryNodeTree'):
    """Fetch an existing node group by exact name, or create it.

    This is the cornerstone of rerunnable scripts. Always pair it with
    clear_node_group() when you intend to rebuild the contents from scratch,
    so reruns mutate the SAME datablock instead of spawning "Name.001".

    Params:
        name (str): exact datablock name to look up / create.
        tree_type (str): 'GeometryNodeTree' (default) or 'ShaderNodeTree'.
    Returns:
        (node_group, created_bool): the datablock and whether it was newly made.
    Version: all (datablock lookup is stable across 4.x/5.x).
    Failure cases:
        - If a group with this name exists but is the WRONG tree_type, this still
          returns it; check `.bl_idname` if mixing shader/geometry trees.
    """
    ng = bpy.data.node_groups.get(name)
    if ng is not None:
        return ng, False
    return bpy.data.node_groups.new(name, tree_type), True


def clear_node_group(tree):
    """Wipe all nodes AND all interface items from a node group.

    Call this on an existing group before rebuilding so a rerun produces an
    identical result rather than appending duplicate nodes/sockets.

    Params:
        tree (NodeTree): the group returned by get_or_create_node_group.
    Returns: None
    Version: interface iteration uses items_tree (4.0+). On <=3.6 this raises
        because `.interface` does not exist -- but this whole pack is 4.x+.
    Failure cases:
        - Removing interface items while iterating the live collection skips
          items; we snapshot to a list() first to avoid that.
    """
    tree.nodes.clear()
    for item in list(tree.interface.items_tree):
        tree.interface.remove(item)


def ensure_object(name, mesh_name=None):
    """Get-or-create an empty mesh object to host a Geometry Nodes modifier.

    Params:
        name (str): object datablock name (use a prefix like "GEN-").
        mesh_name (str|None): mesh datablock name; defaults to `name`.
    Returns: bpy.types.Object (linked to the active scene collection).
    Version: all.
    Failure cases:
        - If `name` exists but is not a MESH object, the existing object is
          returned unchanged; check `obj.type == 'MESH'` if that matters.
        - Newly created objects are linked to scene.collection; if you use
          custom collections, relink afterwards.
    """
    obj = bpy.data.objects.get(name)
    if obj is not None:
        return obj
    me = bpy.data.meshes.get(mesh_name or name) or bpy.data.meshes.new(mesh_name or name)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def ensure_nodes_modifier(obj, mod_name, node_group):
    """Get-or-create a 'NODES' modifier on an object and point it at a group.

    Params:
        obj (Object): host object (from ensure_object).
        mod_name (str): modifier name (shown in the modifier stack).
        node_group (GeometryNodeTree): the top-level group to run.
    Returns: bpy.types.NodesModifier
    Version: modifier creation is stable; assigning .node_group is stable.
        Setting socket VALUES on it is NOT -- use set_modifier_input().
    Failure cases:
        - An existing modifier of a different type with the same name is reused;
          guard with `if existing.type != 'NODES'` if you mix modifier types.
    """
    mod = obj.modifiers.get(mod_name)
    if mod is None or mod.type != 'NODES':
        mod = obj.modifiers.new(mod_name, 'NODES')
    mod.node_group = node_group
    return mod


def ensure_material(name):
    """Get-or-create a material datablock with nodes enabled.

    Params:
        name (str): material datablock name (prefix suggestion: "MAT-").
    Returns: bpy.types.Material
    Version: all.
    Failure cases:
        - Returns the existing material unmodified if present; it does not reset
          the shader graph. Clear node_tree yourself if you need a clean rebuild.
    """
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
    return mat


# ----------------------------------------------------------------------------- #
# NODE CREATION AND LINKING
# ----------------------------------------------------------------------------- #

def new_node(tree, idname, location=(0.0, 0.0), label=None, inputs=None, attrs=None):
    """Create a node in `tree`, set its location, and optionally preset inputs/attrs.

    This is the workhorse. Modelled on Infinigen's transpiler helper style
    (input_kwargs / attrs), kept dependency-free.
    (Pattern ref: https://github.com/princeton-vl/infinigen)

    Params:
        tree (NodeTree): target group.
        idname (str): node type identifier, e.g. 'GeometryNodeMeshCube'. MUST be a
            verified string -- see node_reference_summary.md. Wrong/invented names
            raise RuntimeError.
        location (tuple): (x, y) in the node editor; set it so auto_layout/manual
            placement keeps the graph readable.
        label (str|None): human label shown on the node header.
        inputs (dict|None): {socket_name_or_index: value} to preset default_value
            on UNLINKED input sockets (e.g. {"Size": (1,1,1)}).
        attrs (dict|None): {attr_name: value} for node properties that are NOT
            sockets, e.g. {"operation": 'MULTIPLY'} on a Math node, or
            {"domain": 'POINT'} on Set Position.
    Returns: bpy.types.Node
    Version: identifiers verified against docs.blender.org/api/current. A few nodes
        live under the Shader namespace even inside Geometry trees, e.g.
        'ShaderNodeMath', 'ShaderNodeCombineXYZ' -- this is expected, not a bug.
    Failure cases:
        - RuntimeError on an unknown idname (the #1 AI mistake: hallucinated names).
        - KeyError if an inputs/attrs key does not exist on that node; set values
          by the exact socket name as shown in the UI, or by integer index.
    """
    node = tree.nodes.new(idname)
    node.location = location
    if label:
        node.label = label
    if attrs:
        for k, v in attrs.items():
            setattr(node, k, v)
    if inputs:
        for k, v in inputs.items():
            node.inputs[k].default_value = v
    return node


def link(tree, from_socket, to_socket):
    """Connect an output socket to an input socket.

    Params:
        tree (NodeTree): group containing both nodes.
        from_socket (NodeSocket): an OUTPUT socket (node.outputs[...]).
        to_socket (NodeSocket): an INPUT socket (node.inputs[...]).
    Returns: bpy.types.NodeLink
    Version: all.
    Failure cases:
        - Reversing the arguments (input->output) silently produces a wrong or
          dropped link. Always pass output first, input second.
        - Linking mismatched types (e.g. Geometry into Float) may auto-insert a
          conversion or be refused; check socket types if a link "disappears".
    """
    return tree.links.new(from_socket, to_socket)


def add_group_io(tree, in_label="Group Input", out_label="Group Output"):
    """Add a Group Input and Group Output node to a group.

    Params:
        tree (NodeTree): the group.
        in_label/out_label (str): labels for readability.
    Returns: (group_input_node, group_output_node)
    Version: all (node types 'NodeGroupInput' / 'NodeGroupOutput' are stable).
    Failure cases:
        - These nodes only expose sockets that exist in tree.interface. Call
          expose_socket() (or interface.new_socket) BEFORE wiring to them, or the
          named socket won't be present yet.
    """
    gin = new_node(tree, 'NodeGroupInput', location=(-600, 0), label=in_label)
    gout = new_node(tree, 'NodeGroupOutput', location=(600, 0), label=out_label)
    return gin, gout


def add_group_instance(parent_tree, child_group, location=(0.0, 0.0), label=None):
    """Drop a sub-group into a parent group as a 'GeometryNodeGroup' node.

    This is how you NEST reusable groups instead of building one flat tree.

    Params:
        parent_tree (NodeTree): the tree that will contain the instance.
        child_group (NodeTree): the reusable group to instance.
        location (tuple): position.
        label (str|None): header label.
    Returns: bpy.types.Node (a GeometryNodeGroup whose .node_tree == child_group)
    Version: all. (Setting .node_tree is the supported way to assign the group.)
    Failure cases:
        - Creating a group instance that references itself = infinite recursion;
          Blender will refuse or error. Keep the hierarchy acyclic.
    """
    node = parent_tree.nodes.new('GeometryNodeGroup')
    node.node_tree = child_group
    node.location = location
    if label:
        node.label = label
    return node


# ----------------------------------------------------------------------------- #
# INTERFACE (exposed parameters) -- Blender 4.0+ API
# ----------------------------------------------------------------------------- #

def expose_socket(tree, name, in_out, socket_type,
                  default=None, min=None, max=None, subtype=None,
                  description="", parent_panel=None):
    """Create an interface socket (an exposed parameter) on a node group.

    On the TOP-level group, INPUT sockets become fields in the modifier panel.
    Always create exactly one 'NodeSocketGeometry' INPUT and one OUTPUT for a
    standard modifier group (unless the group is a pure generator with no input).

    Params:
        tree (NodeTree): the group.
        name (str): socket name (what the user sees), e.g. "Bench Length".
        in_out (str): 'INPUT' or 'OUTPUT'.
        socket_type (str): BASE socket type ONLY. Valid examples:
            'NodeSocketGeometry', 'NodeSocketFloat', 'NodeSocketVector',
            'NodeSocketInt', 'NodeSocketBool', 'NodeSocketColor',
            'NodeSocketObject', 'NodeSocketMaterial', 'NodeSocketMenu'.
            DO NOT pass subtype names like 'NodeSocketFloatDistance' here --
            that fails. Set the subtype via the `subtype` arg instead.
        default: value for default_value (type must match the socket).
        min/max: clamp range for numeric sockets (sets min_value/max_value).
        subtype (str|None): e.g. 'DISTANCE', 'FACTOR', 'ANGLE' for floats;
            'TRANSLATION'/'XYZ' for vectors. Applied after creation.
        description (str): tooltip.
        parent_panel (NodeTreeInterfacePanel|None): panel to nest under
            (use make_panel()).
    Returns: bpy.types.NodeTreeInterfaceSocket
    Version: 4.0+ ONLY. On <=3.6 use node_group.inputs/outputs.new() instead.
        Signature per docs: new_socket(name, description='', in_out='INPUT',
        socket_type='NodeSocketFloat', parent=None).
        Ref: https://docs.blender.org/api/current/bpy.types.NodeTreeInterface.html
    Failure cases:
        - Passing a subtype string as socket_type -> creation error.
        - Setting default_value of the wrong Python type (e.g. a float on a Vector
          socket) -> TypeError; vectors want a 3-tuple/list.
        - default/min/max on a Geometry socket -> ignored / not applicable.
    """
    sock = tree.interface.new_socket(
        name=name, description=description, in_out=in_out,
        socket_type=socket_type,
        parent=parent_panel if parent_panel is not None else None,
    )
    if subtype is not None and hasattr(sock, "subtype"):
        sock.subtype = subtype
    if default is not None and hasattr(sock, "default_value"):
        sock.default_value = default
    if min is not None and hasattr(sock, "min_value"):
        sock.min_value = min
    if max is not None and hasattr(sock, "max_value"):
        sock.max_value = max
    return sock


def make_panel(tree, name, default_closed=False):
    """Create a panel to group exposed parameters in the modifier UI.

    Params:
        tree (NodeTree): the group.
        name (str): panel name, e.g. "Dimensions".
        default_closed (bool): whether the panel starts collapsed.
    Returns: bpy.types.NodeTreeInterfacePanel
    Version: 4.0+ (panels did not exist before the interface API).
    Failure cases:
        - Some Blender 4.0.x point releases had panel quirks; 4.1+ is reliable.
    """
    return tree.interface.new_panel(name, default_closed=default_closed)


def move_socket_to_panel(tree, socket, panel, to_index=0):
    """Move an existing interface socket into a panel.

    Useful when you created sockets first and want to organise them after.

    Params:
        tree (NodeTree): the group.
        socket (NodeTreeInterfaceSocket): the socket to move.
        panel (NodeTreeInterfacePanel): destination panel.
        to_index (int): position within the panel.
    Returns: None
    Version: 4.0+. Method: interface.move_to_parent(item, parent, to_index).
        Ref: https://blenderartists.org/t/how-to-move-a-socket-into-a-panel-in-the-nodetree-in-blender-4-0-python/1509176
    Failure cases:
        - Passing an index out of range clamps; passing a panel from a different
          tree is invalid.
    """
    tree.interface.move_to_parent(socket, panel, to_index)


def iter_input_sockets(tree):
    """Yield interface items that are INPUT sockets, in order.

    Handy for setting modifier defaults or reading identifiers at runtime.

    Params: tree (NodeTree)
    Yields: NodeTreeInterfaceSocket (only item_type == 'SOCKET', in_out=='INPUT')
    Version: 4.0+ (items_tree).
    Failure cases:
        - items_tree includes panels too; we filter by item_type.
    """
    for item in tree.interface.items_tree:
        if getattr(item, "item_type", None) == 'SOCKET' and item.in_out == 'INPUT':
            yield item


# ----------------------------------------------------------------------------- #
# SETTING EXPOSED PARAMETER VALUES ON THE MODIFIER  (version-split!)
# ----------------------------------------------------------------------------- #

def get_input_identifier(tree, socket_name):
    """Find the auto-assigned socket identifier (e.g. 'Socket_2') for a name.

    Modifier values are keyed by identifier, NOT by display name, and the
    identifier is assigned by Blender. Read it at runtime rather than hardcoding.

    Params:
        tree (NodeTree): the top-level group on the modifier.
        socket_name (str): the display name, e.g. "Bench Length".
    Returns: str | None (the .identifier, or None if not found among INPUTs)
    Version: 4.0+.
    Failure cases:
        - Two input sockets with the same display name are ambiguous; the first
          match wins. Keep exposed names unique.
    """
    for sock in iter_input_sockets(tree):
        if sock.name == socket_name:
            return sock.identifier
    return None


def set_modifier_input(mod, identifier, value):
    """Set an exposed parameter value on a NODES modifier, version-correctly.

    THIS IS THE BLENDER 5.0 TRAP. Use this function rather than indexing the
    modifier directly, so the same script works on 4.x and 5.x.

    Params:
        mod (NodesModifier): the modifier (from ensure_nodes_modifier).
        identifier (str): the socket identifier (from get_input_identifier).
        value: the value to set (type must match the socket).
    Returns: None
    Version:
        4.x:   mod[identifier] = value                     (IDProperty)
        5.0+:  mod.properties.inputs[identifier].value = value   (RNA)
        Ref: https://developer.blender.org/docs/release_notes/5.0/python_api/
    Failure cases:
        - Wrong identifier -> KeyError. Use get_input_identifier to fetch it.
        - On 4.x, attribute inputs (those exposed as a field/attribute name)
          use a companion "<id>_attribute_name" key + "<id>_use_attribute" flag;
          this helper sets the plain value form only.
    """
    if is_5_or_newer():
        mod.properties.inputs[identifier].value = value
    else:
        mod[identifier] = value


def set_modifier_input_by_name(mod, tree, socket_name, value):
    """Convenience: set an exposed value by display name (resolves identifier).

    Params:
        mod (NodesModifier), tree (NodeTree), socket_name (str), value (any)
    Returns: bool (True if set, False if the name was not found)
    Version: 4.x and 5.x (delegates to set_modifier_input).
    Failure cases: see get_input_identifier / set_modifier_input.
    """
    ident = get_input_identifier(tree, socket_name)
    if ident is None:
        return False
    set_modifier_input(mod, ident, value)
    return True


# ----------------------------------------------------------------------------- #
# MATERIALS
# ----------------------------------------------------------------------------- #

def make_principled_material(name, base_color=(0.8, 0.8, 0.8, 1.0),
                             roughness=0.5, metallic=0.0):
    """Get-or-create a material and set basic Principled BSDF values.

    Params:
        name (str): material name.
        base_color (4-tuple RGBA), roughness (float), metallic (float).
    Returns: bpy.types.Material
    Version: input socket NAMES on Principled BSDF are stable for Base Color /
        Roughness / Metallic across 4.x and 5.x. Some other Principled inputs
        were renamed in 4.0 (e.g. "Subsurface" -> "Subsurface Weight"); if you
        set those, verify the current name.
    Failure cases:
        - If the material already exists with a custom graph, the Principled node
          may be absent; this guards with a None check and skips silently.
    """
    mat = ensure_material(name)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = base_color
        bsdf.inputs["Roughness"].default_value = roughness
        bsdf.inputs["Metallic"].default_value = metallic
    return mat


# ----------------------------------------------------------------------------- #
# LAYOUT AND READABILITY (so generated graphs are human-editable)
# ----------------------------------------------------------------------------- #

def auto_layout(tree, x_step=220.0, y_step=0.0, start=(-600.0, 0.0)):
    """Very simple left-to-right layout pass for readability.

    This is NOT a real graph layout engine -- for complex trees, set
    node.location explicitly per node. But it prevents the "all nodes stacked at
    the origin" mess that makes generated graphs unreadable.

    Params:
        tree (NodeTree), x_step (float), y_step (float), start (tuple)
    Returns: None
    Version: all.
    Failure cases:
        - Ignores actual connectivity, so branchy graphs still need manual
          placement. Treat as a fallback, not a substitute for thoughtful layout.
    """
    x, y = start
    for node in tree.nodes:
        if node.type in {'GROUP_INPUT', 'GROUP_OUTPUT'}:
            continue
        node.location = (x, y)
        x += x_step
        y += y_step


def add_frame(tree, label, nodes, color=None):
    """Group a set of nodes visually under a labelled Frame.

    Params:
        tree (NodeTree): the group.
        label (str): frame text.
        nodes (list[Node]): nodes to parent to the frame.
        color (3-tuple|None): optional RGB frame colour (sets use_custom_color).
    Returns: bpy.types.Node (the frame)
    Version: all ('NodeFrame').
    Failure cases:
        - Parenting nodes from a different tree is invalid; all `nodes` must
          belong to `tree`.
    """
    frame = tree.nodes.new('NodeFrame')
    frame.label = label
    if color is not None:
        frame.use_custom_color = True
        frame.color = color
    for n in nodes:
        n.parent = frame
    return frame


# ----------------------------------------------------------------------------- #
# CLEANUP / HYGIENE
# ----------------------------------------------------------------------------- #

def purge_unused():
    """Remove orphaned datablocks (the equivalent of File > Clean Up > Purge).

    Call at the end of a rebuild to drop node groups/meshes/materials that are
    no longer referenced, keeping the .blend tidy on repeated runs.

    Params: none
    Returns: None
    Version: 3.x+ (use_recursive arg available on modern builds).
    Failure cases:
        - Purges anything with zero users; if you created datablocks you intend
          to reference later but haven't linked yet, link them first.
    """
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True,
                                   do_recursive=True)


# ----------------------------------------------------------------------------- #
# QUICK SELF-CHECK (optional): run this file directly in Blender's Text Editor
# ----------------------------------------------------------------------------- #

def _selfcheck():
    """Build a trivial cube generator to confirm the helpers run on this Blender.

    Safe to delete. Demonstrates the canonical idempotent flow.
    """
    tree, _ = get_or_create_node_group("GN_SelfCheck")
    clear_node_group(tree)
    gin, gout = add_group_io(tree)
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')
    size = expose_socket(tree, "Size", 'INPUT', 'NodeSocketFloat',
                         default=1.0, min=0.0, subtype='DISTANCE')
    cube = new_node(tree, 'GeometryNodeMeshCube', location=(0, 0),
                    inputs={"Size": (1.0, 1.0, 1.0)})
    link(tree, cube.outputs["Mesh"], gout.inputs["Geometry"])
    auto_layout(tree)
    obj = ensure_object("GEN-SelfCheck")
    mod = ensure_nodes_modifier(obj, "SelfCheck", tree)
    set_modifier_input_by_name(mod, tree, "Size", 0.5)
    print("blender_python_helpers self-check OK on Blender", bpy.app.version_string)


if __name__ == "__main__":
    _selfcheck()
