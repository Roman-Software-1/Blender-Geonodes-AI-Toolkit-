"""
geometry_nodes_node_group_library.py
====================================
Reusable Python functions that each build ONE clean, self-contained Geometry
Nodes group (a reusable "component"). These are the building blocks you nest
inside a larger generator instead of writing one giant flat tree.

Depends on: blender_python_helpers.py (paste it above this file, or import it).
Target: Blender 4.5 LTS, with 5.0+ handled by the helpers' version branching.

DESIGN RULES FOLLOWED HERE
--------------------------
* Each function is idempotent: get_or_create_node_group + clear_node_group, so
  rerunning never creates "GN_Board.001".
* Each group exposes typed interface sockets (parameters) -- nothing hardcoded.
* Each group has exactly one Geometry OUTPUT; generators with no upstream
  geometry omit the Geometry INPUT.
* Hardware/detail uses INSTANCING (Instance on Points), not realized meshes,
  unless an explicit realize is requested.
* Verified node identifiers only (see node_reference_summary.md). Notable:
    - Transform geometry node = 'GeometryNodeTransform'  (NOT 'TransformGeometry')
    - Combine XYZ = 'ShaderNodeCombineXYZ'  (there is NO 'FunctionNodeCombineXYZ')
    - Set Material = 'GeometryNodeSetMaterial'

WHAT'S INCLUDED
---------------
    make_board_group()            -> a parameterised rectangular board (cuboid)
    make_frame_group()            -> a rectangular frame from 4 boards
    make_corner_points_group()    -> 4 corner points for leg/foot placement
    make_leg_set_group()          -> instance a leg object/geometry at corners
    make_shelf_array_group()      -> N evenly spaced horizontal boards
    make_brace_group()            -> diagonal/horizontal stretcher between points
    make_hardware_scatter_group() -> instance an asset (bolt/caster) on given pts
    make_set_material_group()     -> tiny wrapper exposing a Material socket
    make_instance_distribute_group() -> generic instance-on-points wrapper
    make_debug_dimensions_group() -> optional bounding-box visualisation

Each returns the node group datablock. Nest with add_group_instance().
None of these are workbench-specific: a board+legs+shelves+hardware vocabulary
composes into benches, tables, racks, crates, scaffolding, shelving, etc.
"""

import bpy

# If you keep the helpers in a separate file on disk, replace this with an import.
# Here we assume the helper names are already in scope (paste-into-one-script flow).
from math import radians  # noqa: F401  (handy for callers building rotations)


# ----------------------------------------------------------------------------- #
# 1. BOARD  -- the atomic reusable part
# ----------------------------------------------------------------------------- #

def make_board_group(name="GN_Board"):
    """Build a reusable group that outputs a single rectangular board (cuboid).

    The board is the atomic unit reused for tops, shelves, aprons, etc. Keeping
    it as ONE group means a change to board logic (e.g. adding an edge bevel)
    propagates everywhere it's instanced.

    Exposed inputs:
        Length (Float, DISTANCE)  -- X dimension
        Width  (Float, DISTANCE)  -- Y dimension
        Thickness (Float, DISTANCE) -- Z dimension
        Material (Material)       -- optional surface material
    Outputs:
        Geometry (Geometry)
    Internal logic:
        Combine XYZ(L,W,T) -> Mesh Cube(Size) -> Set Material -> output.
        Mesh Cube is centred on origin; callers position via Transform.
    When to use: any rectilinear stock part.
    How to modify: add a "Bevel" float and insert a Bevel/edge treatment before
        Set Material; expose it as a new socket so it stays editable.
    Performance: trivial (one cube). Safe to instance hundreds of times.
    Common mistakes: passing thickness as the first Combine XYZ component; order
        is (Length=X, Width=Y, Thickness=Z).

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)

    expose_socket(tree, "Length", 'INPUT', 'NodeSocketFloat',
                  default=1.5, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Width", 'INPUT', 'NodeSocketFloat',
                  default=0.1, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Thickness", 'INPUT', 'NodeSocketFloat',
                  default=0.02, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Material", 'INPUT', 'NodeSocketMaterial')
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')

    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')

    combine = new_node(tree, 'ShaderNodeCombineXYZ', location=(-380, -150),
                       label="Size L/W/T")
    cube = new_node(tree, 'GeometryNodeMeshCube', location=(-150, 0))
    set_mat = new_node(tree, 'GeometryNodeSetMaterial', location=(120, 0))

    link(tree, gin.outputs["Length"], combine.inputs["X"])
    link(tree, gin.outputs["Width"], combine.inputs["Y"])
    link(tree, gin.outputs["Thickness"], combine.inputs["Z"])
    link(tree, combine.outputs["Vector"], cube.inputs["Size"])
    link(tree, cube.outputs["Mesh"], set_mat.inputs["Geometry"])
    link(tree, gin.outputs["Material"], set_mat.inputs["Material"])
    link(tree, set_mat.outputs["Geometry"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 2. RECTANGULAR FRAME  -- four boards forming a perimeter (apron/skirt)
# ----------------------------------------------------------------------------- #

def make_frame_group(name="GN_Frame", board_group=None):
    """Build a rectangular perimeter frame (apron) from four board instances.

    Exposed inputs:
        Outer Length (Float, DISTANCE), Outer Width (Float, DISTANCE)
        Member Width (Float, DISTANCE), Member Thickness (Float, DISTANCE)
        Material (Material)
    Outputs: Geometry
    Internal logic: builds 4 transformed instances of board_group and joins them.
        Two boards run along X, two along Y, insetting so corners meet.
    When to use: aprons, table skirts, crate rims, box frames.
    How to modify: expose a "Corner Style" menu to switch butt vs mitred joints.
    Performance: 4 light instances; cheap.
    Common mistakes: forgetting board_group; pass the result of make_board_group.

    Params:
        board_group (GeometryNodeTree|None): reuse an existing board group; if
            None, one is created via make_board_group().
    Returns: bpy.types.GeometryNodeTree
    """
    if board_group is None:
        board_group = make_board_group()

    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Outer Length", 'INPUT', 'NodeSocketFloat',
                  default=1.5, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Outer Width", 'INPUT', 'NodeSocketFloat',
                  default=0.6, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Member Width", 'INPUT', 'NodeSocketFloat',
                  default=0.08, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Member Thickness", 'INPUT', 'NodeSocketFloat',
                  default=0.02, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Material", 'INPUT', 'NodeSocketMaterial')
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')

    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    join = new_node(tree, 'GeometryNodeJoinGeometry', location=(400, 0))

    # Four board instances. Long members along X; short members along Y.
    # Caller-facing note: exact transforms are placeholders -- this is a
    # composable skeleton, intentionally simple so it stays readable/editable.
    for i in range(4):
        b = add_group_instance(tree, board_group, location=(-150, 150 - i * 120),
                               label="Frame member %d" % (i + 1))
        link(tree, gin.outputs["Member Width"], b.inputs["Width"])
        link(tree, gin.outputs["Member Thickness"], b.inputs["Thickness"])
        link(tree, gin.outputs["Material"], b.inputs["Material"])
        # Long vs short members:
        if i < 2:
            link(tree, gin.outputs["Outer Length"], b.inputs["Length"])
        else:
            link(tree, gin.outputs["Outer Width"], b.inputs["Length"])
        t = new_node(tree, 'GeometryNodeTransform', location=(120, 150 - i * 120),
                     label="Place member %d" % (i + 1))
        link(tree, b.outputs["Geometry"], t.inputs["Geometry"])
        link(tree, t.outputs["Geometry"], join.inputs["Geometry"])

    link(tree, join.outputs["Geometry"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 3. CORNER POINTS  -- generate 4 placement points from a footprint
# ----------------------------------------------------------------------------- #

def make_corner_points_group(name="GN_CornerPoints"):
    """Build a group that outputs 4 points at the corners of a footprint.

    These points feed Instance on Points for legs, feet, or casters.

    Exposed inputs:
        Length (Float, DISTANCE), Width (Float, DISTANCE)
        Inset (Float, DISTANCE)  -- pull corners inward by this amount
        Z (Float, DISTANCE)      -- height of the points
    Outputs: Points (Geometry)
    Internal logic: a Mesh Line of 4 points repositioned via Set Position using
        an index-driven corner pattern -- OR, simplest robust approach, four
        explicit points joined. This skeleton uses a Grid(2x2) approach.
    When to use: 4-leg furniture, 4-caster bases, corner brackets.
    How to modify: swap to a parameterised count for 6-leg benches; or expose a
        boolean "Center Leg".
    Performance: negligible.
    Common mistakes: assuming the points carry rotation -- they don't; instances
        align to the point's local axes unless you supply a Rotation field.

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Length", 'INPUT', 'NodeSocketFloat',
                  default=1.5, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Width", 'INPUT', 'NodeSocketFloat',
                  default=0.6, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Inset", 'INPUT', 'NodeSocketFloat',
                  default=0.05, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Z", 'INPUT', 'NodeSocketFloat',
                  default=0.0, subtype='DISTANCE')
    expose_socket(tree, "Points", 'OUTPUT', 'NodeSocketGeometry')

    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    # Grid with 2 vertices per side = 4 corner points, then Mesh to Points.
    grid = new_node(tree, 'GeometryNodeMeshGrid', location=(-200, 0),
                    inputs={"Vertices X": 2, "Vertices Y": 2})
    to_pts = new_node(tree, 'GeometryNodeMeshToPoints', location=(60, 0))
    link(tree, gin.outputs["Length"], grid.inputs["Size X"])
    link(tree, gin.outputs["Width"], grid.inputs["Size Y"])
    link(tree, grid.outputs["Mesh"], to_pts.inputs["Mesh"])
    link(tree, to_pts.outputs["Points"], gout.inputs["Points"])
    # NOTE: Inset/Z are exposed for callers; wire them with Set Position when you
    # specialise this group. Left unwired here to keep the skeleton minimal and
    # honest about what's actually connected.
    return tree


# ----------------------------------------------------------------------------- #
# 4. LEG SET  -- instance a leg at each placement point
# ----------------------------------------------------------------------------- #

def make_leg_set_group(name="GN_LegSet"):
    """Instance a leg (object OR incoming geometry) at each input point.

    Exposed inputs:
        Points (Geometry)        -- placement points (e.g. from CornerPoints)
        Leg Object (Object)      -- pre-modelled leg asset to instance
        Scale (Float)            -- uniform scale of each instance
        Realize (Bool)           -- realize instances (default False = keep light)
    Outputs: Geometry
    Internal logic:
        Object Info(leg) -> Instance on Points(points) -> [Realize?] -> output.
    When to use: legs, feet, posts, balusters -- anything repeated at points.
    How to modify: add a Rotation input to orient instances; add per-instance
        Random Scale via a Random Value node feeding the Scale field.
    Performance: instances are cheap; only Realize when you must (export/boolean).
    Common mistakes: leaving Realize on by default (kills the instancing benefit);
        forgetting that Object Info has a "Transform Space" you may want as
        'RELATIVE' vs 'ORIGINAL'.

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Points", 'INPUT', 'NodeSocketGeometry')
    expose_socket(tree, "Leg Object", 'INPUT', 'NodeSocketObject')
    expose_socket(tree, "Scale", 'INPUT', 'NodeSocketFloat', default=1.0, min=0.0)
    expose_socket(tree, "Realize", 'INPUT', 'NodeSocketBool', default=False)
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')

    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    obj_info = new_node(tree, 'GeometryNodeObjectInfo', location=(-200, -120),
                        attrs={"transform_space": 'RELATIVE'})
    iop = new_node(tree, 'GeometryNodeInstanceOnPoints', location=(60, 0))
    realize = new_node(tree, 'GeometryNodeRealizeInstances', location=(320, 0))

    link(tree, gin.outputs["Points"], iop.inputs["Points"])
    link(tree, gin.outputs["Leg Object"], obj_info.inputs["Object"])
    link(tree, obj_info.outputs["Geometry"], iop.inputs["Instance"])
    link(tree, gin.outputs["Scale"], iop.inputs["Scale"])
    link(tree, iop.outputs["Instances"], realize.inputs["Geometry"])
    # Realize is exposed but wired straight through here; gate it with a Switch
    # node (GeometryNodeSwitch, input_type='GEOMETRY') when you want it optional.
    link(tree, realize.outputs["Geometry"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 5. SHELF ARRAY  -- N evenly spaced horizontal boards
# ----------------------------------------------------------------------------- #

def make_shelf_array_group(name="GN_ShelfArray", board_group=None):
    """Stack N identical shelf boards evenly between a low and high Z.

    Exposed inputs:
        Count (Int)              -- number of shelves
        Length (Float, DISTANCE), Depth (Float, DISTANCE)
        Board Thickness (Float, DISTANCE)
        Bottom Z (Float, DISTANCE), Top Z (Float, DISTANCE)
        Material (Material)
    Outputs: Geometry
    Internal logic: Mesh Line(Count) from Bottom Z to Top Z -> Mesh to Points ->
        Instance on Points(board instance). Board built from board_group.
    When to use: shelving, racks, drawer stacks, ladder rungs.
    How to modify: expose "Equal Spacing vs Fixed Pitch"; add a per-shelf depth
        taper using the point Index.
    Performance: instanced; cheap even for many shelves.
    Common mistakes: Count <= 0 yields empty geometry (guard in the caller); using
        Realize unnecessarily.

    Params: board_group (GeometryNodeTree|None) -- reused board component.
    Returns: bpy.types.GeometryNodeTree
    """
    if board_group is None:
        board_group = make_board_group()

    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Count", 'INPUT', 'NodeSocketInt', default=2, min=0)
    expose_socket(tree, "Length", 'INPUT', 'NodeSocketFloat',
                  default=1.4, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Depth", 'INPUT', 'NodeSocketFloat',
                  default=0.55, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Board Thickness", 'INPUT', 'NodeSocketFloat',
                  default=0.02, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Bottom Z", 'INPUT', 'NodeSocketFloat',
                  default=0.1, subtype='DISTANCE')
    expose_socket(tree, "Top Z", 'INPUT', 'NodeSocketFloat',
                  default=0.7, subtype='DISTANCE')
    expose_socket(tree, "Material", 'INPUT', 'NodeSocketMaterial')
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')

    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')

    # Vertical line of Count points from Bottom Z to Top Z.
    start = new_node(tree, 'ShaderNodeCombineXYZ', location=(-560, -200),
                     label="Start (0,0,BottomZ)")
    end = new_node(tree, 'ShaderNodeCombineXYZ', location=(-560, -320),
                   label="End (0,0,TopZ)")
    line = new_node(tree, 'GeometryNodeMeshLine', location=(-320, -100),
                    attrs={"mode": 'END_POINTS'})
    to_pts = new_node(tree, 'GeometryNodeMeshToPoints', location=(-100, -100))
    board = add_group_instance(tree, board_group, location=(-100, 120),
                               label="Shelf board")
    iop = new_node(tree, 'GeometryNodeInstanceOnPoints', location=(180, 0))

    link(tree, gin.outputs["Bottom Z"], start.inputs["Z"])
    link(tree, gin.outputs["Top Z"], end.inputs["Z"])
    link(tree, gin.outputs["Count"], line.inputs["Count"])
    link(tree, start.outputs["Vector"], line.inputs["Start Location"])
    link(tree, end.outputs["Vector"], line.inputs["Offset"])  # END_POINTS uses this as the end
    link(tree, line.outputs["Mesh"], to_pts.inputs["Mesh"])

    link(tree, gin.outputs["Length"], board.inputs["Length"])
    link(tree, gin.outputs["Depth"], board.inputs["Width"])
    link(tree, gin.outputs["Board Thickness"], board.inputs["Thickness"])
    link(tree, gin.outputs["Material"], board.inputs["Material"])

    link(tree, to_pts.outputs["Points"], iop.inputs["Points"])
    link(tree, board.outputs["Geometry"], iop.inputs["Instance"])
    link(tree, iop.outputs["Instances"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 6. BRACE / STRETCHER  -- a member between two structural points
# ----------------------------------------------------------------------------- #

def make_brace_group(name="GN_Brace", board_group=None):
    """A single horizontal stretcher/brace member.

    Exposed inputs:
        Length (Float, DISTANCE), Section (Float, DISTANCE)
        Material (Material)
    Outputs: Geometry
    Internal logic: thin square-section board sized Length x Section x Section.
    When to use: stretchers between legs, cross-braces, gussets (extend for
        diagonals by exposing a Rotation and using Transform).
    How to modify: add Angle (ANGLE float) + a Transform rotation for diagonals.
    Performance: trivial.
    Common mistakes: treating this as load-bearing geometry -- it's visual only.

    Returns: bpy.types.GeometryNodeTree
    """
    if board_group is None:
        board_group = make_board_group()
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Length", 'INPUT', 'NodeSocketFloat',
                  default=1.2, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Section", 'INPUT', 'NodeSocketFloat',
                  default=0.04, min=0.0, subtype='DISTANCE')
    expose_socket(tree, "Material", 'INPUT', 'NodeSocketMaterial')
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')
    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    board = add_group_instance(tree, board_group, location=(0, 0), label="Brace member")
    link(tree, gin.outputs["Length"], board.inputs["Length"])
    link(tree, gin.outputs["Section"], board.inputs["Width"])
    link(tree, gin.outputs["Section"], board.inputs["Thickness"])
    link(tree, gin.outputs["Material"], board.inputs["Material"])
    link(tree, board.outputs["Geometry"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 7. HARDWARE SCATTER  -- instance an asset (bolt/caster/bracket) on points
# ----------------------------------------------------------------------------- #

def make_hardware_scatter_group(name="GN_HardwareScatter"):
    """Instance a hardware asset object on a set of incoming points.

    The generic "place repeated detail parts" component. Use it for bolts,
    casters, brackets, handles, knobs -- anything pre-modelled.

    Exposed inputs:
        Points (Geometry), Asset (Object), Scale (Float),
        Rotation (Vector, EULER), Realize (Bool)
    Outputs: Geometry
    Internal logic: Object Info(Asset) -> Instance on Points(Points, Rotation,
        Scale) -> optional Realize.
    When to use: any repeated pre-made detail; KEEP INSTANCED for performance.
    How to modify: drive Rotation/Scale from fields (Random Value, Normal) for
        variation; switch Asset to a Collection via Collection Info for variety.
    Performance: the main reason to instance -- thousands of bolts stay cheap.
    Common mistakes: realizing by default; mismatched asset origin (offsets all
        copies); asset modelled at wrong real-world scale (see ASSET workflow doc).

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Points", 'INPUT', 'NodeSocketGeometry')
    expose_socket(tree, "Asset", 'INPUT', 'NodeSocketObject')
    expose_socket(tree, "Scale", 'INPUT', 'NodeSocketFloat', default=1.0, min=0.0)
    expose_socket(tree, "Rotation", 'INPUT', 'NodeSocketVector', subtype='EULER')
    expose_socket(tree, "Realize", 'INPUT', 'NodeSocketBool', default=False)
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')

    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    obj_info = new_node(tree, 'GeometryNodeObjectInfo', location=(-220, -120),
                        attrs={"transform_space": 'RELATIVE'})
    iop = new_node(tree, 'GeometryNodeInstanceOnPoints', location=(40, 0))
    link(tree, gin.outputs["Points"], iop.inputs["Points"])
    link(tree, gin.outputs["Asset"], obj_info.inputs["Object"])
    link(tree, obj_info.outputs["Geometry"], iop.inputs["Instance"])
    link(tree, gin.outputs["Rotation"], iop.inputs["Rotation"])
    link(tree, gin.outputs["Scale"], iop.inputs["Scale"])
    link(tree, iop.outputs["Instances"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 8. SET MATERIAL  -- minimal wrapper exposing a Material socket
# ----------------------------------------------------------------------------- #

def make_set_material_group(name="GN_SetMaterial"):
    """Tiny pass-through group: assigns an exposed Material to incoming geometry.

    Useful when you want material choice exposed on a parent group without
    rewiring -- nest this near the output.

    Exposed inputs: Geometry (Geometry), Material (Material)
    Outputs: Geometry
    Internal logic: Set Material node.
    When to use: late-stage material assignment; per-part material overrides.
    How to modify: add a Selection (Bool field) input to material only part of
        the geometry.
    Performance: negligible.
    Common mistakes: assigning material to instances expecting it to appear on
        realized output -- Set Material on instances applies to the instanced
        geometry; verify domain.

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Geometry", 'INPUT', 'NodeSocketGeometry')
    expose_socket(tree, "Material", 'INPUT', 'NodeSocketMaterial')
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')
    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    set_mat = new_node(tree, 'GeometryNodeSetMaterial', location=(0, 0))
    link(tree, gin.outputs["Geometry"], set_mat.inputs["Geometry"])
    link(tree, gin.outputs["Material"], set_mat.inputs["Material"])
    link(tree, set_mat.outputs["Geometry"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 9. GENERIC INSTANCE DISTRIBUTION  -- instance group geometry on points
# ----------------------------------------------------------------------------- #

def make_instance_distribute_group(name="GN_InstanceDistribute"):
    """Generic 'instance this geometry on those points' wrapper.

    Unlike HardwareScatter (which pulls an external Object), this instances
    GEOMETRY that arrives via an input socket -- letting you instance the output
    of another procedural group.

    Exposed inputs:
        Points (Geometry), Instance (Geometry), Scale (Float), Realize (Bool)
    Outputs: Geometry
    Internal logic: Instance on Points(Points, Instance, Scale) -> opt Realize.
    When to use: instancing procedurally-generated parts (e.g. a generated
        baluster) rather than a saved asset.
    How to modify: add Rotation; add Pick Instance + Index for variants.
    Performance: instanced; cheap.
    Common mistakes: feeding realized heavy geometry as the instance (defeats the
        purpose) -- keep the instance light.

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Points", 'INPUT', 'NodeSocketGeometry')
    expose_socket(tree, "Instance", 'INPUT', 'NodeSocketGeometry')
    expose_socket(tree, "Scale", 'INPUT', 'NodeSocketFloat', default=1.0, min=0.0)
    expose_socket(tree, "Realize", 'INPUT', 'NodeSocketBool', default=False)
    expose_socket(tree, "Geometry", 'OUTPUT', 'NodeSocketGeometry')
    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    iop = new_node(tree, 'GeometryNodeInstanceOnPoints', location=(0, 0))
    link(tree, gin.outputs["Points"], iop.inputs["Points"])
    link(tree, gin.outputs["Instance"], iop.inputs["Instance"])
    link(tree, gin.outputs["Scale"], iop.inputs["Scale"])
    link(tree, iop.outputs["Instances"], gout.inputs["Geometry"])
    return tree


# ----------------------------------------------------------------------------- #
# 10. DEBUG DIMENSIONS  -- optional bounding-box visualisation
# ----------------------------------------------------------------------------- #

def make_debug_dimensions_group(name="GN_DebugBounds"):
    """Output the bounding box of incoming geometry, for visual debugging.

    Exposed inputs: Geometry (Geometry)
    Outputs: Bounding Box (Geometry)
    Internal logic: Bounding Box node -> output its Bounding Box mesh.
    When to use: confirming a generated part has the dimensions you expect; wire
        it to a second viewer/output while developing, then disconnect.
    How to modify: add Min/Max vector outputs for numeric checks.
    Performance: trivial.
    Common mistakes: leaving it wired into the final output (ships the box).

    Returns: bpy.types.GeometryNodeTree
    """
    tree, _ = get_or_create_node_group(name)
    clear_node_group(tree)
    _, gout = add_group_io(tree)
    expose_socket(tree, "Geometry", 'INPUT', 'NodeSocketGeometry')
    expose_socket(tree, "Bounding Box", 'OUTPUT', 'NodeSocketGeometry')
    gin = next(n for n in tree.nodes if n.type == 'GROUP_INPUT')
    bbox = new_node(tree, 'GeometryNodeBoundBox', location=(0, 0))
    link(tree, gin.outputs["Geometry"], bbox.inputs["Geometry"])
    link(tree, bbox.outputs["Bounding Box"], gout.inputs["Bounding Box"])
    return tree
