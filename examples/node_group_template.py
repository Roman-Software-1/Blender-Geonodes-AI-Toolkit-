"""
examples/node_group_template.py
================================
A MINIMAL, copy-me template for one clean reusable Geometry Nodes group.

Use this as the starting shape for ANY new component group. It demonstrates the
five things every well-formed group does:
    1. Idempotent create (no .001 duplicates on rerun).
    2. Clear before rebuild.
    3. Group Input / Group Output nodes.
    4. Typed, named interface sockets (the parameters).
    5. Verified node identifiers, readable layout, one Geometry output.

Anchored to Blender 4.5 LTS; works on 5.0+ for everything shown here.
Requires the helper functions (paste reusable_components/blender_python_helpers.py
above this, or examples/geometry_nodes_helper_functions.py).
"""

import bpy


def make_template_group(name="GN_Template"):
    """Build a minimal example group: a parameterised box with a material.

    Replace the body with your component's logic. Keep the surrounding structure.

    Exposed inputs:
        Size (Vector, TRANSLATION) -- box dimensions
        Material (Material)
    Outputs:
        Geometry (Geometry)
    Returns: bpy.types.GeometryNodeTree
    """
    # 1 + 2: idempotent create, then clear so reruns rebuild cleanly.
    tree, _created = get_or_create_node_group(name)            # noqa: F821 (helper)
    clear_node_group(tree)                                     # noqa: F821

    # 3: group IO.
    gin, gout = add_group_io(tree)                             # noqa: F821

    # 4: typed, named parameters. Always one Geometry OUTPUT.
    expose_socket(tree, "Size", 'INPUT', 'NodeSocketVector',   # noqa: F821
                  default=(1.0, 1.0, 1.0), subtype='TRANSLATION')
    expose_socket(tree, "Material", 'INPUT', 'NodeSocketMaterial')  # noqa: F821
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')  # noqa: F821

    # 5: body -- verified identifiers, explicit locations, single output.
    cube = new_node(tree, 'GeometryNodeMeshCube', location=(-150, 0))     # noqa: F821
    set_mat = new_node(tree, 'GeometryNodeSetMaterial', location=(120, 0))  # noqa: F821

    link(tree, gin.outputs["Size"], cube.inputs["Size"])       # noqa: F821
    link(tree, cube.outputs["Mesh"], set_mat.inputs["Geometry"])  # noqa: F821
    link(tree, gin.outputs["Material"], set_mat.inputs["Material"])  # noqa: F821
    link(tree, set_mat.outputs["Geometry"], gout.inputs["Geometry"])  # noqa: F821

    return tree


# Example of wiring the group onto an object when run directly in Blender:
if __name__ == "__main__":
    tree = make_template_group()
    obj = ensure_object("GEN-Template")                        # noqa: F821
    mod = ensure_nodes_modifier(obj, "Template", tree)         # noqa: F821
    print("Template group built on Blender", bpy.app.version_string)
