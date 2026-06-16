"""
examples/geometry_nodes_helper_functions.py
============================================
This is the EXAMPLES copy of the helper functions, kept here so the examples/
folder is self-contained for quick demos.

The canonical, fully-documented version lives at:
    reusable_components/blender_python_helpers.py

For any real project, prefer the canonical file. This copy intentionally shows
only the minimal subset most scripts need, so you can see the essential API
surface at a glance without reading the full library.

Everything here is plain bpy, Blender 4.5 LTS anchored, 5.0+ aware.
"""

import bpy


def get_or_create_node_group(name, tree_type='GeometryNodeTree'):
    """Idempotent node-group fetch/create. Returns (group, created_bool)."""
    ng = bpy.data.node_groups.get(name)
    if ng is not None:
        return ng, False
    return bpy.data.node_groups.new(name, tree_type), True


def clear_node_group(tree):
    """Wipe nodes + interface items so a rerun rebuilds cleanly (4.0+ API)."""
    tree.nodes.clear()
    for item in list(tree.interface.items_tree):
        tree.interface.remove(item)


def new_node(tree, idname, location=(0.0, 0.0), label=None, inputs=None, attrs=None):
    """Create a node; preset non-socket attrs and unlinked input defaults."""
    node = tree.nodes.new(idname)          # RuntimeError if idname is invalid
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
    """Connect output -> input. Order matters: output first."""
    return tree.links.new(from_socket, to_socket)


def add_group_io(tree):
    """Add Group Input / Group Output nodes. Returns (gin, gout)."""
    gin = new_node(tree, 'NodeGroupInput', location=(-600, 0))
    gout = new_node(tree, 'NodeGroupOutput', location=(600, 0))
    return gin, gout


def expose_socket(tree, name, in_out, socket_type,
                  default=None, min=None, max=None, subtype=None):
    """Create an interface socket (4.0+). socket_type must be a BASE type name."""
    sock = tree.interface.new_socket(name=name, in_out=in_out, socket_type=socket_type)
    if subtype is not None and hasattr(sock, "subtype"):
        sock.subtype = subtype
    if default is not None and hasattr(sock, "default_value"):
        sock.default_value = default
    if min is not None and hasattr(sock, "min_value"):
        sock.min_value = min
    if max is not None and hasattr(sock, "max_value"):
        sock.max_value = max
    return sock


def ensure_object(name):
    """Get-or-create a mesh object to host the modifier."""
    obj = bpy.data.objects.get(name)
    if obj is not None:
        return obj
    me = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def ensure_nodes_modifier(obj, mod_name, node_group):
    """Get-or-create a NODES modifier and assign the node group."""
    mod = obj.modifiers.get(mod_name)
    if mod is None or mod.type != 'NODES':
        mod = obj.modifiers.new(mod_name, 'NODES')
    mod.node_group = node_group
    return mod


def set_modifier_input_by_name(mod, tree, socket_name, value):
    """Set an exposed value by display name, version-correctly (4.x vs 5.0+)."""
    ident = None
    for item in tree.interface.items_tree:
        if getattr(item, "item_type", None) == 'SOCKET' and item.in_out == 'INPUT':
            if item.name == socket_name:
                ident = item.identifier
                break
    if ident is None:
        return False
    if bpy.app.version >= (5, 0, 0):
        mod.properties.inputs[ident].value = value
    else:
        mod[ident] = value
    return True
