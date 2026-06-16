"""
examples/generator_script_template.py
======================================
The recommended STRUCTURE for any "build a procedural <thing>" Blender script.
This is generic on purpose -- it is the shape an AI should follow whether the
target is a workbench, a shelving unit, a crate, a fence, or a planter.

Pipeline (top to bottom of file):
    SECTION 1  imports + helpers (paste the helper library here)
    SECTION 2  configuration: a single PARAMS dict (the only thing a user edits)
    SECTION 3  materials
    SECTION 4  reusable sub-group builders (or import the node_group library)
    SECTION 5  the top-level assembly group that nests the sub-groups
    SECTION 6  object + modifier wiring (idempotent)
    SECTION 7  push PARAMS onto the modifier (version-correct)
    SECTION 8  optional: layout/frames, purge, report

Anchored to Blender 4.5 LTS; 5.0+ handled via the helpers.

WHY THIS SHAPE
--------------
* One PARAMS dict = one obvious place to change values; everything downstream
  reads from it. (Prevents hardcoded dimensions scattered through the code.)
* Sub-groups are built by dedicated functions = reusable, testable, nameable.
* The assembly group only NESTS and WIRES sub-groups = no giant flat tree.
* Idempotent object/modifier/group creation = safe to rerun forever.
"""

# =========================================================================== #
# SECTION 1 -- imports + helpers
# =========================================================================== #
import bpy
# Paste reusable_components/blender_python_helpers.py here, OR keep it on disk
# and import. For a single pasteable script, inline it above this line.
# from blender_python_helpers import *        # if on sys.path
# from geometry_nodes_node_group_library import *


# =========================================================================== #
# SECTION 2 -- configuration (the ONLY block a user normally edits)
# =========================================================================== #
PARAMS = {
    # Real-world metres. Keep everything at real scale; never bake scale into
    # the object transform.
    "name": "Thing",                 # used for object/group/material names
    "length": 1.5,
    "depth": 0.6,
    "height": 0.9,
    "board_thickness": 0.02,         # snap to nominal stock in your own logic
    "board_width": 0.10,
    "count": 3,                      # e.g. shelves / repeats
    "add_hardware": True,
    "style": 'WORKSHOP',             # drives default choices below
    "wood_color": (0.45, 0.30, 0.18, 1.0),
    "metal_color": (0.30, 0.30, 0.33, 1.0),
}

PREFIX = "GEN"   # object/group naming prefix, e.g. GEN-Thing


# =========================================================================== #
# SECTION 3 -- materials
# =========================================================================== #
def build_materials(p):
    """Create/return the materials this generator needs. Idempotent."""
    wood = make_principled_material(            # noqa: F821 (helper)
        "MAT-%s-Wood" % p["name"], base_color=p["wood_color"], roughness=0.6)
    metal = make_principled_material(           # noqa: F821
        "MAT-%s-Metal" % p["name"], base_color=p["metal_color"],
        roughness=0.35, metallic=0.9)
    return {"wood": wood, "metal": metal}


# =========================================================================== #
# SECTION 4 -- reusable sub-group builders
# (Prefer importing geometry_nodes_node_group_library.py and calling its
#  make_board_group(), make_shelf_array_group(), etc. Shown inline-style here.)
# =========================================================================== #
def build_subgroups(p):
    """Build/refresh every reusable sub-group; return them in a dict.

    Replace these calls with whichever library components your target needs.
    """
    board = make_board_group("GN_%s_Board" % p["name"])              # noqa: F821
    shelves = make_shelf_array_group("GN_%s_Shelves" % p["name"], board)  # noqa: F821
    hardware = make_hardware_scatter_group("GN_%s_Hardware" % p["name"])  # noqa: F821
    return {"board": board, "shelves": shelves, "hardware": hardware}


# =========================================================================== #
# SECTION 5 -- top-level assembly group (NEST + WIRE only)
# =========================================================================== #
def build_assembly_group(p, subgroups, mats):
    """Build the top group that the modifier runs.

    It exposes the user-facing parameters and joins the sub-group outputs.
    This is where you keep the tree FLAT-FREE: it should be mostly group
    instances feeding a Join Geometry, not raw primitive math.
    """
    tree, _ = get_or_create_node_group("GN_%s" % p["name"])          # noqa: F821
    clear_node_group(tree)                                           # noqa: F821
    gin, gout = add_group_io(tree)                                   # noqa: F821

    # --- exposed parameters, organised into panels -----------------------
    dims = make_panel(tree, "Dimensions")                            # noqa: F821
    s_len = expose_socket(tree, "Length", 'INPUT', 'NodeSocketFloat',  # noqa: F821
                          default=p["length"], min=0.0, subtype='DISTANCE',
                          parent_panel=dims)
    s_dep = expose_socket(tree, "Depth", 'INPUT', 'NodeSocketFloat',  # noqa: F821
                          default=p["depth"], min=0.0, subtype='DISTANCE',
                          parent_panel=dims)
    s_hgt = expose_socket(tree, "Height", 'INPUT', 'NodeSocketFloat',  # noqa: F821
                          default=p["height"], min=0.0, subtype='DISTANCE',
                          parent_panel=dims)
    parts = make_panel(tree, "Parts")                                # noqa: F821
    s_cnt = expose_socket(tree, "Count", 'INPUT', 'NodeSocketInt',    # noqa: F821
                          default=p["count"], min=0, parent_panel=parts)
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')  # noqa: F821

    # --- nest sub-groups --------------------------------------------------
    join = new_node(tree, 'GeometryNodeJoinGeometry', location=(500, 0))  # noqa: F821

    shelves = add_group_instance(tree, subgroups["shelves"],         # noqa: F821
                                 location=(150, 80), label="Shelves")
    link(tree, gin.outputs["Length"], shelves.inputs["Length"])      # noqa: F821
    link(tree, gin.outputs["Depth"], shelves.inputs["Depth"])        # noqa: F821
    link(tree, gin.outputs["Count"], shelves.inputs["Count"])        # noqa: F821
    # Material defaults baked into the instance (still editable in UI):
    shelves.inputs["Material"].default_value = mats["wood"]
    link(tree, shelves.outputs["Geometry"], join.inputs["Geometry"])  # noqa: F821

    # (Add legs / braces / hardware sub-groups the same way, each feeding join.)

    link(tree, join.outputs["Geometry"], gout.inputs["Geometry"])    # noqa: F821
    return tree


# =========================================================================== #
# SECTION 6 -- object + modifier (idempotent)
# =========================================================================== #
def attach_to_object(p, tree):
    obj = ensure_object("%s-%s" % (PREFIX, p["name"]))               # noqa: F821
    mod = ensure_nodes_modifier(obj, p["name"], tree)                # noqa: F821
    return obj, mod


# =========================================================================== #
# SECTION 7 -- push PARAMS onto the modifier (version-correct values)
# =========================================================================== #
def apply_params(p, tree, mod):
    set_modifier_input_by_name(mod, tree, "Length", p["length"])     # noqa: F821
    set_modifier_input_by_name(mod, tree, "Depth", p["depth"])       # noqa: F821
    set_modifier_input_by_name(mod, tree, "Height", p["height"])     # noqa: F821
    set_modifier_input_by_name(mod, tree, "Count", p["count"])       # noqa: F821


# =========================================================================== #
# SECTION 8 -- run
# =========================================================================== #
def generate(p=PARAMS):
    mats = build_materials(p)
    subgroups = build_subgroups(p)
    tree = build_assembly_group(p, subgroups, mats)
    obj, mod = attach_to_object(p, tree)
    apply_params(p, tree, mod)
    print("Built %s-%s on Blender %s" % (PREFIX, p["name"], bpy.app.version_string))
    return obj


if __name__ == "__main__":
    generate()
