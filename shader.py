import bpy
import os
from .enums import *

# ------------------------------------------------------------
# Shader Import Data
# ------------------------------------------------------------

SHADER_CLAMP        = "GX_Clamp"
SHADER_UV           = "HSD_GetUVData"
SHADER_UVTRANSFORM  = "HSD_UVTransform"
SHADER_TEVCC        = "HSD_TevCC"
SHADER_TEVCOLOR     = "HSD_TevColor"
SHADER_TEV          = "HSD_Tev"
SHADER_MATERIAL     = "HSD_Material"

SHADER_LIST = [
    SHADER_CLAMP,
    SHADER_UV,
    SHADER_UVTRANSFORM,
    SHADER_TEVCC,
    SHADER_TEVCOLOR,
    SHADER_TEV,
    SHADER_MATERIAL,
]

def load_shaders():
    blend_path = os.path.join(os.path.dirname(__file__), "resources", "HsdShaderGroup.blend")
    if not os.path.exists(blend_path):
        print(f"Resource .blend not found: {blend_path}")
        return

    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
        # Only load the groups that exist in the file and aren't already loaded
        groups_to_append = [
            g for g in SHADER_LIST
            if g in data_from.node_groups and g not in bpy.data.node_groups
        ]
        data_to.node_groups = groups_to_append

    # if groups_to_append:
    #     print(f"Loaded node groups: {', '.join(groups_to_append)}")
    # else:
    #     print("All node groups already loaded.")

# ------------------------------------------------------------
# Shader Node Helpers
# ------------------------------------------------------------

def remove_all_incoming_links(node):
    """
    Removes only the incoming links for this shader node
    """
    tree = node.id_data

    for link in list(tree.links):
        if link.to_node == node:
            tree.links.remove(link)

def remove_all_links(node):
    """
    Removes all links for this shader node
    """
    tree = node.id_data

    for link in list(tree.links):
        if link.from_node == node or link.to_node == node:
            tree.links.remove(link)

# ------------------------------------------------------------
# TextureHelpers
# ------------------------------------------------------------

def texture_get_index(tex_prop):
    """
    Gets the index of this texture layer in the parent material
    """
    mat = tex_prop.id_data
    
    if not "hsd" in mat:
        return -1
    
    return next(
        (i for i, elem in enumerate(mat.hsd.textures) if elem == tex_prop),
        -1
    )

def assign_image_to_shader(tex_prop, image):
    """
    Assigns a bpy Image to the given texture slot in the shader
    """
    mat = tex_prop.id_data
    if not mat or not mat.use_nodes:
        return
    
    index = texture_get_index(tex_prop)
    if index == -1:
        return

    node = mat.node_tree.nodes.get(f"TEX{index}")
    if not node or node.type != 'TEX_IMAGE':
        return

    # Assign the image from the property
    node.image = image

def update_texture_image(tex_prop, ctx):
    """
    Update callback for when texture image changes
    Updates the texture in the shader
    """
    mat = tex_prop.id_data
    
    if len(tex_prop.textures) <= 0 or tex_prop.texture_index >= len(tex_prop.textures):
        assign_image_to_shader(tex_prop, None)
        return
    
    assign_image_to_shader(tex_prop, tex_prop.textures[tex_prop.texture_index].image)

# ------------------------------------------------------------
# TEV Shader Operations
# ------------------------------------------------------------

def tev_color_set_input(links, input, cc, tev, key):
    """
    Sets the color input for tev
    """
    match input:
        case "GX_CC_TEXC":
            links.new(cc.outputs["TEX_RGB"], tev.inputs[key])
        case "GX_CC_TEXA":
            links.new(cc.outputs["TEX_AAA"], tev.inputs[key])
        case "GX_CC_ZERO":
            tev.inputs[key].default_value = (0, 0, 0, 0)
        case "GX_CC_ONE":
            tev.inputs[key].default_value = (1, 1, 1, 1)
        case "GX_CC_HALF":
            tev.inputs[key].default_value = (0.5, 0.5, 0.5, 0.5)
        case "KONST_RGB":
            links.new(cc.outputs["KONST_RGB"], tev.inputs[key])
        case "KONST_RRR":
            links.new(cc.outputs["KONST_RRR"], tev.inputs[key])
        case "KONST_GGG":
            links.new(cc.outputs["KONST_GGG"], tev.inputs[key])
        case "KONST_BBB":
            links.new(cc.outputs["KONST_BBB"], tev.inputs[key])
        case "KONST_AAA":
            links.new(cc.outputs["KONST_AAA"], tev.inputs[key])
        case "TEX0_RGB":
            links.new(cc.outputs["TEX0_RGB"], tev.inputs[key])
        case "TEX0_AAA":
            links.new(cc.outputs["TEX0_AAA"], tev.inputs[key])
        case "TEX1_RGB":
            links.new(cc.outputs["TEX1_RGB"], tev.inputs[key])
        case "TEX1_AAA":
            links.new(cc.outputs["TEX1_AAA"], tev.inputs[key])
        case _:
            print("invalid")  # Default case

def tev_alpha_set_input(links, input, cc, tev, key):
    """
    Sets the alpha input for tev
    """
    match input:
        case "GX_CC_TEXA":
            links.new(cc.outputs["TEX_A"], tev.inputs[key])
        case "GX_CC_ZERO":
            tev.inputs[key].default_value = 0
        case "KONST_R":
            links.new(cc.outputs["KONST_R"], tev.inputs[key])
        case "KONST_G":
            links.new(cc.outputs["KONST_G"], tev.inputs[key])
        case "KONST_B":
            links.new(cc.outputs["KONST_B"], tev.inputs[key])
        case "KONST_A":
            links.new(cc.outputs["KONST_A"], tev.inputs[key])
        case "TEX0_A":
            links.new(cc.outputs["TEX0_A"], tev.inputs[key])
        case "TEX1_A":
            links.new(cc.outputs["TEX1_A"], tev.inputs[key])
        case _:
            print("invalid")  # Default case

def tev_bias_get_value(bias):
    """
    Converts TevBias from enum to float
    """
    match bias:
        case "GX_TB_ADDHALF":
            return 0.5
        case "GX_TB_SUBHALF":
            return -0.5
    return 0.0

def tev_scale_get_value(scale):
    """
    Converts TevScale from enum to float
    """
    match scale:
        case "GX_CS_SCALE_1":
            return 1.0
        case "GX_CS_SCALE_2":
            return 2.0
        case "GX_CS_SCALE_4":
            return 4.0
        case "GX_CS_DIVIDE_2":
            return 0.5
    return 0.5

# ------------------------------------------------------------
# Texture Pass Operations
# ------------------------------------------------------------

def clear_all_passes(nodes, str):
    """
    Clears all texture pass data from the shader
    """
    for i in range(8):
        if f"{str}{i}" in nodes:
            remove_all_links(nodes[f"{str}{i}"])
            nodes.remove(nodes[f"{str}{i}"]);

def create_texture_pass(nodes, links, op, prev, tev, teva):
    """
    Creates Color texture pass nodes in the shader
    """
    curr = tev.outputs["Color"]
    blending = tev.outputs["Blending"]

    match op:
        case "MODULATE" | "ADD" | "SUB":
            node = nodes.new('ShaderNodeVectorMath')
            
            match op:
                case "MODULATE":
                    node.operation = "MULTIPLY"
                case "ADD":
                    node.operation = "ADD"
                case "SUB":
                    node.operation = "SUBTRACT"
                    
            links.new(prev, node.inputs[0])
            links.new(curr, node.inputs[1])
            
            return node, node.outputs[0]
        case "REPLACE":
            node = nodes.new('ShaderNodeVectorMath')
            node.operation = "ADD"
            links.new(curr, node.inputs[0])
            return node, node.outputs[0]
        case "BLEND":
            node = nodes.new('ShaderNodeMix')
            node.data_type = "VECTOR"
            
            links.new(blending, node.inputs[0])
            links.new(prev, node.inputs[4])
            links.new(curr, node.inputs[5])
            
            return node, node.outputs["Result"]
        case "ALPHA_MASK":
            node = nodes.new('ShaderNodeMix')
            node.data_type = "VECTOR"
            
            links.new(teva.outputs["Value"], node.inputs[0])
            links.new(prev, node.inputs[4])
            links.new(curr, node.inputs[5])
            
            return node, node.outputs["Result"]
            
#        # TODO: rgb mask
    
    return None, prev

def create_alpha_pass(nodes, links, op, prev, tev, teva):
    """
    Creates Alpha texture pass nodes in the shader
    """
    curr = teva.outputs["Value"]
    blending = tev.outputs["Blending"]

    match op:
        case "MODULATE" | "ADD" | "SUB":
            node = nodes.new('ShaderNodeMath')
            
            match op:
                case "MODULATE":
                    node.operation = "MULTIPLY"
                case "ADD":
                    node.operation = "ADD"
                case "SUB":
                    node.operation = "SUBTRACT"
                    
            links.new(prev, node.inputs[0])
            links.new(curr, node.inputs[1])
            
            return node, node.outputs[0]
        case "REPLACE":
            node = nodes.new('ShaderNodeMath')
            node.operation = "ADD"
            links.new(curr, node.inputs[0])
            return node, node.outputs[0]
        case "BLEND":
            node = nodes.new('ShaderNodeMix')
            node.data_type = "FLOAT"
            
            links.new(blending, node.inputs[0])
            links.new(prev, node.inputs[2])
            links.new(curr, node.inputs[3])
            
            return node, node.outputs["Result"]
            
#        # TODO: alpha mask
    
    return None, prev

# ------------------------------------------------------------
# Texture Callbacks
# ------------------------------------------------------------

def update_tev_links(self, ctx):
    """
    Update callback for regenerating TEV links in the shader
    """
    mat = self.id_data
    
    index = texture_get_index(self)
    if index == -1:
        return;
    
    tree = mat.node_tree
    links = tree.links
    
    tex = self
    tev     = tree.nodes[f"TEV{index}"]
    teva    = tree.nodes[f"TEVA{index}"]
    cc      = tree.nodes[f"TEVCC{index}"]
    
    remove_all_incoming_links(tev)
    remove_all_incoming_links(teva)
    
    if tex.color_tev and tex.use_tev:
        tev_color_set_input(links, tex.color_a, cc, tev, 'A')
        tev_color_set_input(links, tex.color_b, cc, tev, 'B')
        tev_color_set_input(links, tex.color_c, cc, tev, 'C')
        tev_color_set_input(links, tex.color_d, cc, tev, 'D')
    else:
        tev_color_set_input(links, "GX_CC_ZERO", cc, tev, 'A')
        tev_color_set_input(links, "GX_CC_ZERO", cc, tev, 'B')
        tev_color_set_input(links, "GX_CC_ZERO", cc, tev, 'C')
        tev_color_set_input(links, "GX_CC_TEXC", cc, tev, 'D')
        
    if tex.alpha_tev and tex.use_tev:
        tev_alpha_set_input(links, tex.alpha_a, cc, teva, 'A')
        tev_alpha_set_input(links, tex.alpha_b, cc, teva, 'B')
        tev_alpha_set_input(links, tex.alpha_c, cc, teva, 'C')
        tev_alpha_set_input(links, tex.alpha_d, cc, teva, 'D')
    else:
        tev_alpha_set_input(links, "GX_CC_ZERO", cc, teva, 'A')
        tev_alpha_set_input(links, "GX_CC_ZERO", cc, teva, 'B')
        tev_alpha_set_input(links, "GX_CC_ZERO", cc, teva, 'C')
        tev_alpha_set_input(links, "GX_CC_TEXA", cc, teva, 'D')

def update_texture_data(tex_prop, ctx):
    """
    Updates Shader with all current texture data
    """
    mat = tex_prop.id_data
    tree = mat.node_tree
    index = texture_get_index(tex_prop)
    
    if index == -1:
        return
    
    if not f"TEX{index}" in tree.nodes:
        return
    
    tex = tree.nodes[f"TEX{index}"]
    match tex_prop.mag_filter:
        case "GX_NEAR" | "GX_NEAR_MIP_NEAR" | "GX_NEAR_MIP_LIN":
            tex.interpolation = "Closest"
        case _:
            tex.interpolation = "Linear"
    
    links = tree.links
    geom = tree.nodes["Geometry Node"]
    uv = tree.nodes[f"UV{index}"]
    uvmap = tree.nodes[f"UVMap{index}"]
    remove_all_incoming_links(uv)
    
#    TODO: when would you even use these
#    ("GX_TG_BINRM",     "BiNormal", ""),
#    ("GX_TG_TANGENT",   "Tangent",  ""),
#    ("GX_TG_COLOR0",    "Color0",   ""),
#    ("GX_TG_COLOR1",    "Color1",   ""),

    match tex_prop.uv_src:
        case "GX_TG_POS":
            links.new(geom.outputs["Position"], uv.inputs['UV'])
        case "GX_TG_NRM":
            links.new(geom.outputs["Normal"], uv.inputs['UV'])
        case "GX_TG_TEX0" | "GX_TG_TEXCOORD0":
            uvmap.uv_map = "GX_VA_TEX0"
        case "GX_TG_TEX1" | "GX_TG_TEXCOORD1":
            uvmap.uv_map = "GX_VA_TEX1"
        case "GX_TG_TEX2" | "GX_TG_TEXCOORD2":
            uvmap.uv_map = "GX_VA_TEX2"
        case "GX_TG_TEX3" | "GX_TG_TEXCOORD3":
            uvmap.uv_map = "GX_VA_TEX3"
        case "GX_TG_TEX4" | "GX_TG_TEXCOORD4":
            uvmap.uv_map = "GX_VA_TEX4"
        case "GX_TG_TEX5" | "GX_TG_TEXCOORD5":
            uvmap.uv_map = "GX_VA_TEX5"
        case "GX_TG_TEX6" | "GX_TG_TEXCOORD6":
            uvmap.uv_map = "GX_VA_TEX6"
        case "GX_TG_TEX7":
            uvmap.uv_map = "GX_VA_TEX7"
    
    if "GX_TG_TEX" in tex_prop.uv_src:
        links.new(uvmap.outputs["UV"], uv.inputs['UV'])
    uv.inputs["UvType"].default_value = next(i for i, t in enumerate(tex_uv_coord_input) if t[0] == tex_prop.uv_coord)
    
    uvt = tree.nodes[f"UVT{index}"]
    uvt.inputs["WrapS"].default_value = next(i for i, t in enumerate(tex_wrap_mode) if t[0] == tex_prop.wraps)
    uvt.inputs["WrapT"].default_value = next(i for i, t in enumerate(tex_wrap_mode) if t[0] == tex_prop.wrapt)
    uvt.inputs["RepeatX"].default_value = tex_prop.repeats
    uvt.inputs["RepeatY"].default_value = tex_prop.repeatt
    
    tev = tree.nodes[f"TEV{index}"]
    if tex_prop.color_tev:
        tev.inputs["Operation"].default_value   = next(i for i, t in enumerate(tev_color_op) if t[0] == tex_prop.color_op)
        tev.inputs["Bias"].default_value        = tev_bias_get_value(tex_prop.color_bias)
        tev.inputs["Scale"].default_value       = tev_scale_get_value(tex_prop.color_scale)
        tev.inputs["Clamp"].default_value       = tex_prop.color_clamp
    else:
        tev.inputs["Operation"].default_value   = 0
        tev.inputs["Bias"].default_value        = 0.0
        tev.inputs["Scale"].default_value       = 1.0
        tev.inputs["Clamp"].default_value       = True
    
    tev = tree.nodes[f"TEVA{index}"]
    if tex_prop.alpha_tev:
        tev.inputs["Operation"].default_value   = next(i for i, t in enumerate(tev_alpha_op) if t[0] == tex_prop.alpha_op)
        tev.inputs["Bias"].default_value        = tev_bias_get_value(tex_prop.alpha_bias)
        tev.inputs["Scale"].default_value       = tev_scale_get_value(tex_prop.alpha_scale)
        tev.inputs["Clamp"].default_value       = tex_prop.alpha_clamp
    else:
        tev.inputs["Operation"].default_value   = 0
        tev.inputs["Bias"].default_value        = 0.0
        tev.inputs["Scale"].default_value       = 1.0
        tev.inputs["Clamp"].default_value       = True

# ------------------------------------------------------------
# Material Callbacks
# ------------------------------------------------------------

def material_update_texture_layers(self, ctx):
    mat = self.id_data
    
    tree = mat.node_tree
    nodes = tree.nodes
    links = tree.links
    
    if not "Material Node" in nodes:
        return
    
    clear_all_passes(nodes, "ExtPass")
    clear_all_passes(nodes, "AmbientPass")
    clear_all_passes(nodes, "DiffusePass")
    clear_all_passes(nodes, "SpecularPass")
    
    hsd = mat.hsd
    
    prev_ext = nodes["Material Node"].outputs["Color"]
    pass_ext = 0
    xoff_ext = -2200
    
    prev_ambient = nodes["Ambient Node"].outputs["Color"]
    pass_ambient = 0
    xoff_ambient = -2200

    prev_diffuse = nodes["Diffuse Node"].outputs["Color"]
    pass_diffuse = 0
    xoff_diffuse = -2200

    prev_specular = nodes["Specular Node"].outputs["Color"]
    pass_specular = 0
    xoff_specular = -2200
    
    prev_alpha = nodes["Alpha Node"].outputs["Value"]
    pass_alpha = 0
    xoff_alpha = -2200

    tex_index = 0;
    for t in hsd.textures:
        tev = nodes[f"TEV{tex_index}"]
        teva = nodes[f"TEVA{tex_index}"]
        
        if t.is_ext:
            node, prev_ext = create_texture_pass(nodes, links, t.color_pass, prev_ext, tev, teva)
            if node is not None:
                node.name = f"ExtPass{pass_ext}"
                node.location = (xoff_ext, 0)
                xoff_ext += 200
                pass_ext += 1
            
        if t.is_ambient:
            node, prev_ambient = create_texture_pass(nodes, links, t.color_pass, prev_ambient, tev, teva)
            if node is not None:
                node.name = f"AmbientPass{pass_ambient}"
                node.location = (xoff_ambient, -300)
                xoff_ambient += 200
                pass_ambient += 1
        
        if t.is_diffuse:
            node, prev_diffuse = create_texture_pass(nodes, links, t.color_pass, prev_diffuse, tev, teva)
            if node is not None:
                node.name = f"DiffusePass{pass_diffuse}"
                node.location = (xoff_diffuse, -600)
                xoff_diffuse += 200
                pass_diffuse+=1
                
        if t.is_specular:
            node, prev_specular = create_texture_pass(nodes, links, t.color_pass, prev_specular, tev, teva)
            if node is not None:
                node.name = f"SpecularPass{pass_specular}"
                node.location = (xoff_specular, -900)
                xoff_specular += 200
                pass_specular += 1
        
        if t.alpha_pass != "NONE":
            node, prev_alpha = create_alpha_pass(nodes, links, t.alpha_pass, prev_alpha, tev, teva)
            if node is not None:
                node.name = f"AlphaPass{pass_alpha}"
                node.location = (xoff_alpha, -1200)
                xoff_alpha += 200
                pass_alpha += 1
        
        tex_index+=1
        
    # final connect to material
    material_node = nodes["Material Node"]
    alpha_mix = nodes["Vertex Alpha Mix"]
    vertex_mix = nodes["Vertex Color Mix"]
    
    remove_all_incoming_links(material_node);
    remove_all_incoming_links(alpha_mix);
    remove_all_incoming_links(vertex_mix);
    
    links.new(prev_ambient, material_node.inputs["AmbientColor"])
    
    if hsd.enable_diffuse:
        links.new(prev_diffuse, material_node.inputs["DiffuseColor"])
    
        if hsd.enable_specular:
            links.new(prev_specular, material_node.inputs["SpecularColor"])
       
        # TODO: the ext node isn't quite linking correctly, see rocket star in air ride
        links.new(prev_ext, vertex_mix.inputs[1]) 
    else:
        links.new(prev_diffuse, vertex_mix.inputs[1])

    links.new(prev_alpha, alpha_mix.inputs[1])
    
    if hsd.enable_vertex:
        vertex_color = nodes["Vertex Color Node"]
        
        links.new(vertex_color.outputs["Color"], vertex_mix.inputs[0])
        links.new(vertex_color.outputs["Alpha"], alpha_mix.inputs[0])

def texture_update_material_layers(self, ctx):
    mat = self.id_data
    material_update_texture_layers(mat, ctx)

        
def update_texture_entry_image(self, ctx):
    mat = self.id_data
    
    if not hasattr(mat, "hsd"):
        return
    
    for layer in mat.hsd.textures:
        update_texture_image(layer, ctx)
        
def update_scene_props(self, ctx):
    if not "HSD_Material" in bpy.data.node_groups:
        return
    
    group_node = bpy.data.node_groups["HSD_Material"]
    
    if "Light Input" in group_node.nodes:
        n = group_node.nodes["Light Input"]
        n.inputs["Vector"].default_value = self.light_pos
    
    if "Ambient Light" in group_node.nodes:
        light = group_node.nodes["Ambient Light"]
        light.outputs["Color"].default_value = self.ambient_color
        

def material_update_prop(self, ctx):
    mat = self.id_data
    
    if self.enable_xlu:
        if self.xlu_ext or self.disable_z:
            # TODO: alpha testing
            mat.blend_method = "BLEND"
        else:
            mat.blend_method = "CLIP"
    else:
        mat.blend_method = "OPAQUE"
    
    match self.culling:
        case "NONE":
            mat.use_backface_culling = False
        case "FRONT" | "BACK":
            mat.use_backface_culling = True

# ------------------------------------------------------------
# Drivers
# ------------------------------------------------------------

def clear_hsd_drivers(mat):
    """
    Clears all drivers for this material
    """
    if not mat.use_nodes:
        return

    for node in mat.node_tree.nodes:
        for inp in node.inputs:
            try:
                inp.driver_remove("default_value")
            except TypeError:
                pass

def shader_bind(mat, path, node_name, socket_name, is_output=False):
    """
    Binds material property to a shader node
    """
    material_node = mat.node_tree.nodes.get(node_name)
    if not material_node:
        return

    if is_output:
        socket = material_node.outputs[socket_name]
    else:
        socket = material_node.inputs[socket_name]

    # Remove existing driver if the socket is not linked
    if not socket.is_linked:
        socket.driver_remove("default_value")

    # Access the property dynamically
    prop_value = mat.path_resolve(path)
    if prop_value is None:
        return
    
    # Determine if the property is a vector or float
    try:
        length = len(prop_value)
        is_vector = True
    except TypeError:
        is_vector = False

    if is_vector:
        for i in range(len(prop_value)):
            fcurve = socket.driver_add("default_value", i)
            drv = fcurve.driver
            drv.type = 'SCRIPTED'

            var = drv.variables.new()
            var.name = "c"
            var.type = 'SINGLE_PROP'

            targ = var.targets[0]
            targ.id_type = 'MATERIAL'
            targ.id = mat
            targ.data_path = f'{path}[{i}]'

            drv.expression = "c"
    else:
        fcurve = socket.driver_add("default_value")
        drv = fcurve.driver
        drv.type = 'SCRIPTED'

        var = drv.variables.new()
        var.name = "c"
        var.type = 'SINGLE_PROP'

        targ = var.targets[0]
        targ.id_type = 'MATERIAL'
        targ.id = mat
        targ.data_path = f'{path}'

        drv.expression = "c"

def bind_material_to_shader(mat):
    """
    Binds material properties to a shader node
    """
    clear_hsd_drivers(mat)
    hsd = mat.hsd
    
    shader_bind(mat, "hsd.ambient",     "Ambient Node",    "Color",     is_output=True)
    shader_bind(mat, "hsd.diffuse",     "Diffuse Node",    "Color",     is_output=True)
    shader_bind(mat, "hsd.specular",    "Specular Node",   "Color",     is_output=True)
    shader_bind(mat, "hsd.shininess",   "Material Node",   "Shininess")
    shader_bind(mat, "hsd.alpha",       "Alpha Node",      "Value",     is_output=True)

    for i in range(len(hsd.textures)):
        tex = hsd.textures[i]
        
        # Texture transforms
        shader_bind(mat, f"hsd.textures[{i}].tx", f"UVT{i}", "TX")
        shader_bind(mat, f"hsd.textures[{i}].ty", f"UVT{i}", "TY")
        shader_bind(mat, f"hsd.textures[{i}].tz", f"UVT{i}", "TZ")
        shader_bind(mat, f"hsd.textures[{i}].rx", f"UVT{i}", "RX")
        shader_bind(mat, f"hsd.textures[{i}].ry", f"UVT{i}", "RY")
        shader_bind(mat, f"hsd.textures[{i}].rz", f"UVT{i}", "RZ")
        shader_bind(mat, f"hsd.textures[{i}].sx", f"UVT{i}", "SX")
        shader_bind(mat, f"hsd.textures[{i}].sy", f"UVT{i}", "SY")
        shader_bind(mat, f"hsd.textures[{i}].sz", f"UVT{i}", "SZ")
        
        # Constant colors
        shader_bind(mat, f"hsd.textures[{i}].konst",        f"TEVCC{i}", "Konst")
        shader_bind(mat, f"hsd.textures[{i}].konst[3]",     f"TEVCC{i}", "KonstAlpha")
        shader_bind(mat, f"hsd.textures[{i}].color0",       f"TEVCC{i}", "Tex0")
        shader_bind(mat, f"hsd.textures[{i}].color0[3]",    f"TEVCC{i}", "Tex0Alpha")
        shader_bind(mat, f"hsd.textures[{i}].color1",       f"TEVCC{i}", "Tex1")
        shader_bind(mat, f"hsd.textures[{i}].color1[3]",    f"TEVCC{i}", "Tex1Alpha")
        
        # Tex blending
        shader_bind(mat, f"hsd.textures[{i}].blending", f"TEV{i}", "Blending")

# ------------------------------------------------------------
# Shader Generator
# ------------------------------------------------------------

def generate_gx_nodes(mat):
    """
    Generates an hsd shader for this material
    """
    mat.use_nodes = True
    tree = mat.node_tree
    nodes = tree.nodes
    links = tree.links

    nodes.clear()
    links.clear()
    
    # --------------------------------------------------
    # PARAMS
    # --------------------------------------------------
    
    spacing = 300;
    node_x = -spacing * (16)
    node_y = 0
    texture_spacing = -spacing * 2;
    
    # --------------------------------------------------
    # GEOMETRY PASS
    # --------------------------------------------------
    
    geom = nodes.new("ShaderNodeNewGeometry")
    geom.name = "Geometry Node"
    geom.location = (node_x, 0)
    node_x += spacing
    
    # --------------------------------------------------
    # UV MAP PASS
    # --------------------------------------------------
    
    tex_count = len(mat.hsd.textures)
    for i in range(tex_count):
        uv_node = nodes.new("ShaderNodeUVMap")
        uv_node.name = f"UVMap{i}"
        uv_node.location = (node_x, i * texture_spacing)
    
    node_y = 0
    node_x += spacing
    
    # --------------------------------------------------
    # UV_SAMPLE PASS
    # --------------------------------------------------
    
    for i in range(tex_count):
        uv = nodes.new('ShaderNodeGroup')
        uv.node_tree = bpy.data.node_groups[SHADER_UV]
        uv.name = f"UV{i}"
        uv.location = (node_x, i * texture_spacing)
    
    node_x += spacing
    
    # --------------------------------------------------
    # UV TRANSFORM PASS
    # --------------------------------------------------
    
    for i in range(tex_count):
        uvt = nodes.new('ShaderNodeGroup')
        uvt.node_tree = bpy.data.node_groups[SHADER_UVTRANSFORM]
        uvt.name = f"UVT{i}"
        uvt.location = (node_x, i * texture_spacing)
        links.new(nodes[f"UV{i}"].outputs["Vector"], uvt.inputs['UV'])
    
    node_x += spacing
    
    # --------------------------------------------------
    # TEXTURE SAMPLE PASS
    # --------------------------------------------------
    
    for i in range(tex_count):
        tex = nodes.new('ShaderNodeTexImage')
        tex.name = f"TEX{i}"
        tex.location = (node_x, i * texture_spacing)
        tex.extension = "EXTEND"
        links.new(nodes[f"UVT{i}"].outputs["Vector"], tex.inputs['Vector'])
    
    node_x += spacing
    
    # --------------------------------------------------
    # TEV SELECT PASS
    # --------------------------------------------------
    
    for i in range(tex_count):
        cc = nodes.new('ShaderNodeGroup')
        cc.name = f"TEVCC{i}"
        cc.node_tree = bpy.data.node_groups[SHADER_TEVCC]
        cc.location = (node_x, i * texture_spacing)
        links.new(nodes[f"TEX{i}"].outputs["Color"], cc.inputs['Texture'])
        links.new(nodes[f"TEX{i}"].outputs["Alpha"], cc.inputs['Alpha'])
    
    node_x += spacing
    
    # --------------------------------------------------
    # TEV PASS
    # --------------------------------------------------
    
    for i in range(tex_count):
        tev = nodes.new('ShaderNodeGroup')
        tev.name = f"TEV{i}"
        tev.node_tree = bpy.data.node_groups[SHADER_TEVCOLOR]
        tev.location = (node_x, i * texture_spacing)
        links.new(nodes[f"TEVCC{i}"].outputs["TEX_RGB"], tev.inputs['D'])
        
        teva = nodes.new('ShaderNodeGroup')
        teva.name = f"TEVA{i}"
        teva.node_tree = bpy.data.node_groups[SHADER_TEV]
        teva.location = (node_x, i * texture_spacing - 300)
        links.new(nodes[f"TEVCC{i}"].outputs["TEX_A"], teva.inputs['D'])
    
    node_x += spacing
    
    # --------------------------------------------------
    # COLOR LAYER PASS
    # --------------------------------------------------
    
    n = nodes.new('ShaderNodeRGB')
    n.label = "Ambient Color"
    n.name = "Ambient Node"
    n.location = (-2400, -300)
    
    n = nodes.new('ShaderNodeRGB')
    n.label = "Diffuse Color"
    n.name = "Diffuse Node"
    n.location = (-2400, -600)
    
    n = nodes.new('ShaderNodeRGB')
    n.label = "Specular Color"
    n.name = "Specular Node"
    n.location = (-2400, -900)
    
    n = nodes.new('ShaderNodeValue')
    n.label = "Alpha"
    n.name = "Alpha Node"
    n.location = (-2400, -1200)
    n.outputs[0].default_value = 1.0
    
    # --------------------------------------------------
    # MATERIAL PASS
    # --------------------------------------------------
    
    node_x = -300 * (3)
    material = nodes.new('ShaderNodeGroup')
    material.node_tree = bpy.data.node_groups[SHADER_MATERIAL]
    material.name = "Material Node"
    material.location = (node_x, node_y)
    
    node_y += material.height
    
    vertex_color = nodes.new('ShaderNodeVertexColor')
    vertex_color.name = "Vertex Color Node"
    vertex_color.location = (node_x, node_y)
    
    node_x += spacing
    node_y = -200
    
    # --------------------------------------------------
    # VERTEX COLOR PASS
    # --------------------------------------------------
    
    vertex_alpha = nodes.new('ShaderNodeMath')
    vertex_alpha.name = "Vertex Alpha Mix"
    vertex_alpha.label = "Vertex Alpha Mix"
    vertex_alpha.location = (node_x, node_y)
    vertex_alpha.operation = "MULTIPLY"
    vertex_alpha.inputs[0].default_value = 1
    
    node_y += 100
    
    alpha = nodes.new('ShaderNodeBsdfTransparent')
    alpha.location = (node_x, node_y)
    
    node_y += 200
    
    vertex_mix = nodes.new('ShaderNodeVectorMath')
    vertex_mix.name = "Vertex Color Mix"
    vertex_mix.label = "Vertex Color Mix"
    vertex_mix.location = (node_x, node_y)
    vertex_mix.operation = "MULTIPLY"
    vertex_mix.inputs[0].default_value = (1, 1, 1)

    node_y = 0
    node_x += spacing
    
    # --------------------------------------------------
    # FINAL MIX PASS
    # --------------------------------------------------
    
    mix = nodes.new('ShaderNodeMixShader')
    mix.name = "Alpha Mix Node"
    mix.location = (node_x, 0.0)
    links.new(vertex_alpha.outputs["Value"], mix.inputs[0])
    links.new(vertex_mix.outputs["Vector"], mix.inputs[2])
    links.new(alpha.outputs["BSDF"], mix.inputs[1])
    
    out = nodes.new("ShaderNodeOutputMaterial")

    links.new(mix.outputs[0], out.inputs['Surface'])

    mat.hsd.on_shader_gen()
    bind_material_to_shader(mat)
    
    return mat

# ------------------------------------------------------------
# Frame Handlers
# ------------------------------------------------------------

def hsd_texture_frame_handler(scene):
    for obj in scene.objects:
        if not obj.type == 'MESH':
            continue
        for mat in obj.data.materials:
            if mat is None or not hasattr(mat, "hsd"):
                continue
            hsd = mat.hsd
            
            for tex in hsd.textures:
                if tex.texture_index != tex.prev_index:
                    update_texture_image(tex, None)
                tex.prev_index = tex.texture_index