import json
import bpy
import mathutils
from mathutils import Vector, Matrix
from pathlib import Path

ENGINE_TO_BLENDER = Matrix((
    (1, 0, 0, 0),
    (0, 0, -1, 0),
    (0, 1, 0, 0),
    (0, 0, 0, 1),
))
BLENDER_TO_ENGINE = ENGINE_TO_BLENDER.inverted()

def parent_mesh_to_bone(mesh_obj, armature_obj, bone_name):
    # Ensure we are in Object Mode
    bpy.ops.object.mode_set(mode='OBJECT')

    mesh_obj.parent = armature_obj
    mesh_obj.parent_type = 'BONE'
    mesh_obj.parent_bone = bone_name

# Make sure there is a vertex group for each bone
def ensure_vertex_group(obj, name):
    if name not in obj.vertex_groups:
        return obj.vertex_groups.new(name=name)
    return obj.vertex_groups[name]

def ensure_uv_layer(mesh, name):
    if name not in mesh.uv_layers:
        return mesh.uv_layers.new(name=name)
    return mesh.uv_layers[name]

def ensure_color_layer(mesh, name):
    if name not in mesh.color_attributes:
        return mesh.color_attributes.new(
            name=name,
            type='FLOAT_COLOR',
            domain='CORNER'
        )
    return mesh.color_attributes[name]

def add_armature_modifier(mesh_obj, arm_obj):
    mod = mesh_obj.modifiers.new("Armature", 'ARMATURE')
    mod.object = arm_obj
    mod.use_vertex_groups = True


def import_materialdata(material_data, obj, directory):
    mat = bpy.data.materials.new(name="Material")
    mat.use_nodes = True
    
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)
    
    if not hasattr(mat, "hsd"):
        return
    
    # Import Material Data
    hsd = mat.hsd
    for key in material_data:
        if not key == "textures" and not key == "transparency" and hasattr(hsd, key):
            setattr(hsd, key, material_data[key])
    
    if "transparency" in material_data and not material_data["transparency"] is None:
        hsd.xlu_ext = True
        for key in material_data["transparency"]:
            if hasattr(hsd, key):
                setattr(hsd, key, material_data["transparency"][key])
    else:
        hsd.xlu_ext = False
    
    if not "textures" in material_data:
        return
    
    # Import Textures
    for tex_data in material_data["textures"]:
        tex = hsd.textures.add()
        
        for key in tex_data:
            if hasattr(tex, key):
                setattr(tex, key, tex_data[key])
                
        if "file" in tex_data:
            entry = tex.textures.add()
            entry.image = bpy.data.images.load(
                filepath=str(directory / tex_data["file"]),
                check_existing=True
            )
        
        if "tev" in tex_data and not tex_data["tev"] is None:
            tex["use_tev"] = True
    
    hsd.generate_shader()

def expand_vertices(
    positions,
    triangles,
    normals=None,
    uvs_list=None,
    colors_list=None,
    weights=None,
):
    vert_map = {}
    out_remap = {}
    out_verts = []
    out_faces = []
    eps = 6

    def make_key(idx):
        pos = positions[idx]
        
        key = (
            round(pos[0], eps), round(pos[1], eps), round(pos[2], eps),
        )
        
        if normals:
            nrm = normals[idx]
            key += ((round(nrm[0], 6), round(nrm[1], 6), round(nrm[2], 6)),)
        
        if uvs_list:
            for uvl in uvs_list:
                uv = uvl[idx]
                key += ((round(uv[0],6), round(uv[1],6)),)
                
        if colors_list:
            for clrl in colors_list:
                clr = clrl[idx]
                key += ((round(clr[0],6), round(clr[1],6), round(clr[2],6), round(clr[3],6)),)
                
        # if weights:
        #     key += (wgt,)
        
        return key, pos

    for tri in triangles:
        face = []
        for corner_idx in tri:
            key, pos = make_key(corner_idx)

            if key in vert_map:
                v_idx = vert_map[key]
            else:
                v_idx = len(out_verts)
                vert_map[key] = v_idx
                out_verts.append(pos)

            out_remap[v_idx] = corner_idx
            face.append(v_idx)
        out_faces.append(tuple(face))

    return out_verts, out_faces, out_remap


def import_meshdata(mesh_data, arm, bones, directory):
    
    # --------------------------------------------------
    # VALIDATION
    # --------------------------------------------------
    
    if not "GX_VA_POS" in mesh_data["data"]:
        return
    
    # --------------------------------------------------
    # INITIAL DATA
    # --------------------------------------------------
    
    pos     = mesh_data["data"]["GX_VA_POS"]
    tri     = mesh_data["triangles"]
    skin    = mesh_data["skin"]
    
    # --------------------------------------------------
    # BUILD VERTEX LIST
    # --------------------------------------------------
    
    pos = [
        (pos[i], pos[i+1], pos[i+2])
        for i in range(0, len(pos), 3)
    ]
    
    # --------------------------------------------------
    # BUILD FACE LIST
    # --------------------------------------------------
    
    triangles = [
        (tri[i], tri[i+2], tri[i+1])
        for i in range(0, len(tri), 3)
    ]
    
    # --------------------------------------------------
    # REMAP TOPOLOGY FOR NORMALS
    # --------------------------------------------------
    
    nrm = None
    uv_layers = None
    color_layers = None
    weights = None
    
    if "GX_VA_NRM" in mesh_data["data"]:
        d = mesh_data["data"]["GX_VA_NRM"]
        nrm = [
            (d[i], d[i+1], d[i+2])
            for i in range(0, len(d), 3)
        ]
        
    if "GX_VA_TEX0" in mesh_data["data"]:
        d = mesh_data["data"]["GX_VA_TEX0"]
        tex = [
            (d[i], d[i+1])
            for i in range(0, len(d), 2)
        ]
        uv_layers = [tex]
    
    verts, faces, remap = expand_vertices(pos, triangles, nrm, uv_layers)

    # --------------------------------------------------
    # CREATE MESH
    # --------------------------------------------------
    
    mesh = bpy.data.meshes.new("ImportedMesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    
    obj = bpy.data.objects.new("ImportedMesh", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    
    # --------------------------------------------------
    # APPLY NORMALS
    # --------------------------------------------------
    
    for poly in mesh.polygons:
        poly.use_smooth = True
    
    if "GX_VA_NRM" in mesh_data["data"]:
        nrm     = mesh_data["data"]["GX_VA_NRM"]

        normals = [
            (nrm[i], nrm[i+1], nrm[i+2])
            for i in range(0, len(nrm), 3)
        ]
        
        # Compute averaged vertex normals
        vertex_normals = [mathutils.Vector((0,0,0)) for _ in mesh.vertices]
        counts = [0] * len(mesh.vertices)

        # Accumulate face corner normals
        for poly in mesh.polygons:
            for li in poly.loop_indices:
                loop = mesh.loops[li]
                v_idx = loop.vertex_index
                vertex_normals[v_idx] += mathutils.Vector(normals[remap[v_idx]])
                counts[v_idx] += 1

        # Normalize
        for i, n in enumerate(vertex_normals):
            if counts[i] > 0:
                vertex_normals[i] = (n / counts[i]).normalized()

        # Assign averaged normal to all loops
        loop_normals = [vertex_normals[loop.vertex_index] for loop in mesh.loops]

        mesh.normals_split_custom_set(loop_normals)
        
    # --------------------------------------------------
    # IMPORT MATERIAL
    # --------------------------------------------------

    import_materialdata(mesh_data["material"], obj, directory);
    
    # --------------------------------------------------
    # IMPORT COLORS
    # --------------------------------------------------
    
    for key in mesh_data["data"]:
        if "GX_VA_CLR" in key:
            layer_name = key;
            color_data = mesh_data["data"][key]
                
            layer = ensure_color_layer(mesh, layer_name)

            for loop in mesh.loops:
                vi = remap[loop.vertex_index]
                base = vi * 4

                r = color_data[base + 0]
                g = color_data[base + 1]
                b = color_data[base + 2]
                a = color_data[base + 3]

                layer.data[loop.index].color = (r, g, b, a)
                
            assert len(layer.data) == len(mesh.loops)

    
    # --------------------------------------------------
    # IMPORT TEXCOORDS
    # --------------------------------------------------
    
    for key in mesh_data["data"]:
        if "GX_VA_TEX" in key:
            layer_name = key
            uv_data = mesh_data["data"][key]
            
            uv_layer = ensure_uv_layer(mesh, layer_name)

            for loop in mesh.loops:
                vi = remap[loop.vertex_index]
                u = uv_data[vi * 2 + 0]
                v = uv_data[vi * 2 + 1]

                # Flip V for Blender if needed
                uv_layer.data[loop.index].uv = (u, 1.0 - v)
                
            assert len(mesh.uv_layers[layer_name].data) == len(mesh.loops)

    # --------------------------------------------------
    # IMPORT SKIN
    # --------------------------------------------------

    if "GX_VA_PNMTXIDX" in mesh_data["data"]:
        mtxid = mesh_data["data"]["GX_VA_PNMTXIDX"]
        vcount = len(obj.data.vertices)
        
        for v in range(vcount):
            indices = skin["bones"][mtxid[remap[v]]]
            weights = skin["weights"][mtxid[remap[v]]]

            for i, w in zip(indices, weights):
                if w <= 0.0:
                    continue

                bone_name = bones[i]["name"]

                if bone_name not in arm.data.bones:
                    continue

                vg = ensure_vertex_group(obj, bone_name)
                vg.add([v], w, 'REPLACE')
    
    add_armature_modifier(obj, arm)

    return obj



# Importing ------------------------------------------------------------


def import_skl(filepath):
    path = Path(filepath)
    directory = path.parent

    # Load data from file
    with open(filepath, "r") as f:
        data = json.load(f)
    bones = data["bones"]

    # Create armature
    arm = bpy.data.armatures.new("ImportedArmature")
    obj = bpy.data.objects.new("ImportedArmature", arm)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj

    # transform so Y is up and Z is forward
    obj.matrix_world = ENGINE_TO_BLENDER
    obj.show_in_front = True

    # Enter edit mode to begin creating bones
    bpy.ops.object.mode_set(mode='EDIT')
    edit_bones = arm.edit_bones

    created = []
    EPS = 0.001

    # Create bones and import mesh
    for i, b in enumerate(bones):
        eb = edit_bones.new(b["name"])
        created.append(eb)
        
        # Prevent zero-length collapse
        eb.head = Vector((0, 0, 0))
        eb.tail = eb.head + Vector((0, EPS, 0))

    # Parent bones
    for i, b in enumerate(bones):
        p = b["parent"]
        if p >= 0:
            created[i].parent = created[p]

    # --- Set octahedral display ---
    for eb in created:
        eb.show_wire = True

    # Apply pose
    bpy.ops.object.mode_set(mode='POSE')
    for i, pb in enumerate(obj.pose.bones):
        b = bones[i]
        pb.rotation_mode = 'XYZ'
        pb.location = (b["tx"], b["ty"], b["tz"])
        pb.rotation_euler = (b["rx"], b["ry"], b["rz"])
        pb.scale = (1, 1, 1)

    # Bake to rest pose
    bpy.ops.pose.armature_apply()
    for i, pb in enumerate(obj.pose.bones):
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        
        b = bones[i]
        pb.scale = (b["sx"], b["sy"], b["sz"])

    arm.display_type = 'STICK'
    arm.show_axes = True
    bpy.ops.object.mode_set(mode='OBJECT')

    # Import mesh
    for i, b in enumerate(bones):
        if  len(b["mesh"]) > 0:
            for m in b["mesh"]:
                mesh_obj = import_meshdata(m, obj, bones, directory)
                parent_mesh_to_bone(mesh_obj, obj, b["name"])

    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='OBJECT')