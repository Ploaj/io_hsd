import bpy
import json
from mathutils import Matrix
from pathlib import Path

import bpy
import json
from mathutils import Matrix
from pathlib import Path

ENGINE_TO_BLENDER = Matrix((
    (1, 0, 0, 0),
    (0, 0, -1, 0),
    (0, 1, 0, 0),
    (0, 0, 0, 1),
))
BLENDER_TO_ENGINE = ENGINE_TO_BLENDER.inverted()

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

def find_armature(context):
    for obj in context.scene.objects:
        if obj.type == 'ARMATURE':
            return obj
    return None

def triangulated_mesh(obj, context):
    deps = context.evaluated_depsgraph_get()
    eval_obj = obj.evaluated_get(deps)
    mesh = eval_obj.to_mesh()
    mesh.calc_loop_triangles()
#    mesh.calc_normals_split()
    return mesh

def r6(x):
    return round(float(x), 6)

def is_uv_valid(c):
    match c:
        case "GX_VA_TEX0" | "GX_VA_TEX1" | "GX_VA_TEX2" | "GX_VA_TEX3" | "GX_VA_TEX4" | "GX_VA_TEX5" | "GX_VA_TEX6" | "GX_VA_TEX7":
            return True
        case _:
            return False

def is_color_valid(c):
    match c:
        case "GX_VA_CLR0" | "GX_VA_CLR1":
            return True
        case _:
            return False

def serialize_rna_property(prop, value):
    """
    Convert any Blender RNA property to a JSON-friendly Python value.
    Handles scalars, vectors, enums, bools, ints.
    """
    # Skip pointers / collections
    if prop.type in {'POINTER', 'COLLECTION'}:
        return None

    # Enum
    if prop.type == 'ENUM':
        if prop.is_enum_flag:
            return list(value)  # set of identifiers
        else:
            return value  # string
        
    # Boolean
    if prop.type == 'BOOLEAN':
        return bool(value)

    # Array (vector) properties
    if prop.array_length > 0:
        # Decide component type
        if prop.type in {'INT', 'INT_VECTOR'}:
            return [int(value[i]) for i in range(prop.array_length)]
        else:
            # float vector
            return [round(float(value[i]), 6) for i in range(prop.array_length)]

    # Scalar int
    if prop.type == 'INT':
        return int(value)

    # Scalar float
    if prop.type == 'FLOAT':
        return round(float(value), 6)
    
    # Fallback (string, etc)
    return value

def serialize_blender_props(obj, props):
    m = {}
    rna = obj.bl_rna
    for p in props:
        if not hasattr(obj, p):
            continue
        
        prop = rna.properties.get(p)
        if prop is None or prop.identifier == "rna_type":
            continue

        val = getattr(obj, p)
        serialized = serialize_rna_property(prop, val)
        if serialized is not None:
            m[p] = serialized
    return m

# ------------------------------------------------------------
# Export Bones
# ------------------------------------------------------------

def export_bones(arm_obj):
    arm = arm_obj.data
    bones = []
    binds = []

    # Object space conversion
    world = BLENDER_TO_ENGINE @ arm_obj.matrix_world

    for i, b in enumerate(arm.bones):
        parent = -1
        if b.parent:
            parent = list(arm.bones).index(b.parent)

        # Rest pose matrix (armature space)
        m = world @ b.matrix_local.copy()
        
        if b.parent:
            m = (world @ b.parent.matrix_local).inverted() @ m
        
        loc = m.to_translation()
        rot = m.to_euler('XYZ')
        scl = m.to_scale()

        bones.append({
            "name": b.name,
            "parent": parent,

            # Rest pose transform
            "tx": r6(loc.x),
            "ty": r6(loc.y),
            "tz": r6(loc.z),

            "rx": r6(rot.x),
            "ry": r6(rot.y),
            "rz": r6(rot.z),

            "sx": r6(scl.x),
            "sy": r6(scl.y),
            "sz": r6(scl.z),

            "mesh": []
        })
        
        binds.append((world @ b.matrix_local).inverted())

    return bones, binds

# ------------------------------------------------------------
# Export Material
# ------------------------------------------------------------

def export_material(mat):
    
    if not hasattr(mat, "hsd"):
        return {}
    
    hsd = mat.hsd
    
    material_props = [
        "enable_constant",
        "enable_diffuse",
        "enable_specular",
        "enable_vertex",
        "enable_xlu",
        "disable_z",
        "ambient",
        "diffuse",
        "specular",
        "shininess",
        "alpha",
        "culling",
    ]
    
    m = serialize_blender_props(hsd, material_props)
    
    transparent_props = [
        "flags",
        "alphaRef0",
        "alphaRef1",
        "destinationAlpha",
        "blendMode",
        "srcFactor",
        "dstFactor",
        "blendOp",
        "depthFunction",
        "alphaComp0",
        "alphaComp1",
        "alphaOp",
    ]
    
    if hsd.xlu_ext:
        m["transparency"] = serialize_blender_props(hsd, transparent_props)
    
    texture_props = [
        "fmt",
        "fmt_pal",
        "texMapID",
        "uv_src",
        "repeats",
        "repeatt",
        "tx",
        "ty",
        "tz",
        "rx",
        "ry",
        "rz",
        "sx",
        "sy",
        "sz",
        "is_ambient",
        "is_diffuse",
        "is_specular",
        "is_shadow",
        "is_ext",
        "uv_coord",
        "color_pass",
        "alpha_pass",
        "bumpMap",
        "wraps",
        "wrapt",
        "blending",
        "mag_filter",
    ]
    
    tev_props = [
        "konst",
        "color0",
        "color1",
        "color_tev",
        "color_op",
        "color_bias",
        "color_scale",
        "color_clamp",
        "color_a",
        "color_b",
        "color_c",
        "color_d",
        "alpha_tev",
        "alpha_op",
        "alpha_bias",
        "alpha_scale",
        "alpha_clamp",
        "alpha_a",
        "alpha_b",
        "alpha_c",
        "alpha_d",
    ]
    
    m["textures"] = []
    for t in hsd.textures:
        if len(t.textures) == 0 or t.texture_index >= len(t.textures):
            continue
        
        tex = serialize_blender_props(t, texture_props)
        
        img = t.textures[t.texture_index].image
        raw = bpy.path.abspath(img.filepath)
        path = Path(raw.rstrip("/\\"))
        tex["file"] = path.name
        print(path.name)
        
        if t.use_tev:
            tex["tev"] = serialize_blender_props(t, tev_props)
        
        m["textures"].append(tex)
    
    return m

# ------------------------------------------------------------
# Export Mesh
# ------------------------------------------------------------

def export_mesh(obj, arm_obj, bones, bone_world_matrix_inv, context):
    mesh = triangulated_mesh(obj, context)

    vert_map = {}
    positions = []
    normals = []
    uvs = {}
    colors = {}

    triangles = []

    has_skin = False
    skin_bones = []
    skin_weights = []
    
    bone_index = {b["name"]: i for i, b in enumerate(bones)}

    def make_key(loop):
        v = mesh.vertices[loop.vertex_index]

        # Position
        p = v.co
        key = (
            r6(p.x), r6(p.y), r6(p.z),
            r6(loop.normal.x), r6(loop.normal.y), r6(loop.normal.z),
        )

        # UVs
        for uvl in mesh.uv_layers:
            if is_uv_valid(uvl.name):
                uv = uvl.data[loop.index].uv
                key += (r6(uv.x), r6(1.0 - uv.y))

        # Colors
        for cl in mesh.color_attributes:
            if is_color_valid(cl.name):
                c = cl.data[loop.index].color
                key += (r6(c[0]), r6(c[1]), r6(c[2]), r6(c[3]))

        return key

    for tri in mesh.loop_triangles:
        face = []

        for li in tri.loops:
            loop = mesh.loops[li]
            k = make_key(loop)

            if k not in vert_map:
                idx = len(positions)
                vert_map[k] = idx

                v = mesh.vertices[loop.vertex_index]
                
                # Build transform matrices
                obj_to_world = BLENDER_TO_ENGINE @ obj.matrix_world
                
                normal_matrix = (
                    bone_world_matrix_inv.to_3x3() @
                    obj_to_world.to_3x3()
                ).inverted().transposed()

                # Position
                p = obj_to_world @ v.co
                p = bone_world_matrix_inv @ p
                positions.append((r6(p.x), r6(p.y), r6(p.z)))

                # Normal
                n = normal_matrix @ loop.normal
                n.normalize()
                normals.append((r6(n.x), r6(n.y), r6(n.z)))

                # UVs
                for uvl in mesh.uv_layers:
                    if is_uv_valid(uvl.name):
                        uvs.setdefault(uvl.name, []).append((
                            r6(uvl.data[li].uv.x),
                            r6(1.0 - uvl.data[li].uv.y)
                        ))

                # Colors
                for cl in mesh.color_attributes:
                    if is_color_valid(cl.name):
                        c = cl.data[loop.index].color
                        colors.setdefault(cl.name, []).append((
                            r6(c[0]), r6(c[1]), r6(c[2]), r6(c[3])
                        ))

                # Skinning
                indices = []
                weights = []

                for g in v.groups:
                    name = obj.vertex_groups[g.group].name
                    if name in bone_index and g.weight > 0.0:
                        indices.append(bone_index[name])
                        weights.append(r6(g.weight))
                        
                if len(indices) > 0:
                    has_skin = True

                skin_bones.append(indices)
                skin_weights.append(weights)
            else:
                idx = vert_map[k]

            face.append(idx)

        # Match importer winding
        triangles.append((face[0], face[2], face[1]))

    # Flatten arrays
    data = {}

    if has_skin:
        data["GX_VA_PNMTXIDX"] = list(range(len(positions)))

    data["GX_VA_POS"] = [c for v in positions for c in v]
    data["GX_VA_NRM"] = [c for n in normals for c in n]

    for name, layer in colors.items():
        data[name] = [c for col in layer for c in col]

    for name, layer in uvs.items():
        data[name] = [c for uv in layer for c in uv]

    return {
        "data": data,
        "triangles": [i for tri in triangles for i in tri],
        "skin": {
            "bones": skin_bones,
            "weights": skin_weights,
        },
        "material": export_material(mesh.materials[0]) if len(mesh.materials) > 0 else {}
    }

# ------------------------------------------------------------
# Export Scene
# ------------------------------------------------------------

def export_skl(filepath, context):
    # arm = find_armature(context)
    # if not arm:
    #     raise RuntimeError("No armature found")

    if len(context.selected_objects) == 0:
        return

    obj = context.selected_objects[0]

    if not obj.type == "ARMATURE":
        return
    
    arm = obj

    bones, binds = export_bones(arm)

    for obj in context.scene.objects:
        if obj.type == 'MESH' and obj.parent == arm:
            parent_bone = obj.parent_bone
            
            if parent_bone is None:
                idx = -1  # no parent
            else:
                idx = next((i for i, b in enumerate(bones) if b["name"] == parent_bone), -1)
            
            bind = Matrix.Identity(4)
            if idx >= 0:
                bind = binds[idx] # arm.matrix_world * binds[idx]
#            else:
#                bind = BLENDER_TO_ENGINE * arm.matrix_world

            if idx == -1:
                idx = 0

            bones[idx]["mesh"].append(export_mesh(obj, arm, bones, bind, context))

    with open(filepath, "w") as f:
        json.dump({"bones": bones}, f, indent=2)

    print("Exported:", filepath)
