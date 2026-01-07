import bpy
from bpy.props import (
    EnumProperty,
    FloatProperty,
    FloatVectorProperty,
    BoolProperty,
    IntProperty,
)
from .enums import *
from bpy.types import PropertyGroup
from .shader import update_scene_props, update_texture_image, update_texture_data, update_tev_links, material_update_prop, update_texture_entry_image, texture_update_material_layers, material_update_texture_layers, generate_gx_nodes

class HSDSceneProps(bpy.types.PropertyGroup):
    light_pos: FloatVectorProperty(
        name="Light Position",
        size=3,
        subtype='XYZ',
        default=(1.0, -1.0, 1.0),
        update=update_scene_props,
    )
    
    ambient_color: FloatVectorProperty(
        name="Ambient Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0, 1.0),
        update=update_scene_props,
    )
    
class HSDTextureEntry(bpy.types.PropertyGroup):
    image: bpy.props.PointerProperty(
        type=bpy.types.Image,
        update=update_texture_entry_image,
    )
    
class HSDTextureProps(bpy.types.PropertyGroup):
    
    textures: bpy.props.CollectionProperty(
        type=HSDTextureEntry
    )
    
    texture_index: bpy.props.IntProperty(
        name="Texture Slot",
        min=0,
        description="Used for texture animation.",
        update=update_texture_image,
    )
    
    fmt: EnumProperty(
        name="Image Format",
        items=gx_img_fmt,
        default="CMP",
    )
    
    fmt_pal: EnumProperty(
        name="Tlut Format",
        items=gx_tlut_fmt,
        default="RGB565",
    )
    
    prev_index: bpy.props.IntProperty(
        default=-1
    )
    
    # TODO: bump
    
    mag_filter: EnumProperty(
        name="Mag Filter",
        items=tex_filter,
        default="GX_LINEAR",
        update=update_texture_data,
    )
    
    color_pass: EnumProperty(
        name="Color Op",
        items=color_pass_operation,
        default="MODULATE",
        update=texture_update_material_layers,
    )
    
    alpha_pass: EnumProperty(
        name="Alpha Op",
        items=alpha_pass_operation,
        default="NONE",
        update=texture_update_material_layers,
    )
    
    uv_src: EnumProperty(
        name="Gen",
        items=tex_gen,
        default="GX_TG_TEX0",
        update=update_texture_data,
    )
    
    uv_coord: EnumProperty(
        name="Coord",
        items=tex_uv_coord_input,
        default="UV",
        update=update_texture_data,
    )
    
    wraps: EnumProperty(
        name="Wrap S",
        items=tex_wrap_mode,
        default="REPEAT",
        update=update_texture_data,
    )
    
    wrapt: EnumProperty(
        name="Wrap T",
        items=tex_wrap_mode,
        default="REPEAT",
        update=update_texture_data,
    )
    
    repeats: IntProperty(
        name="Repeat S",
        default=1,
        update=update_texture_data,
    )
    
    repeatt: IntProperty(
        name="Repeat T",
        default=1,
        update=update_texture_data,
    )
    
    tx: FloatProperty(
        name="TX",
        description="X translation of the UV data",
    )
    
    ty: FloatProperty(
        name="TY",
        description="Y translation of the UV data",
    )
    
    tz: FloatProperty(
        name="TZ",
        description="Z translation of the UV data",
    )
    
    rx: FloatProperty(
        name="RX",
        description="X rotation of the UV data",
    )
    
    ry: FloatProperty(
        name="RY",
        description="Y rotation of the UV data",
    )
    
    rz: FloatProperty(
        name="RZ",
        description="Z rotation of the UV data",
    )
    
    sx: FloatProperty(
        name="SX",
        description="X scale of the UV data",
        default=1.0,
    )
    
    sy: FloatProperty(
        name="SY",
        description="Y scale of the UV data",
        default=1.0,
    )
    
    sz: FloatProperty(
        name="SZ",
        description="Z scale of the UV data",
        default=1.0,
    )
    
    blending: FloatProperty(
        name="Blending",
        description="Value used with Blend operation",
        default=1.0,
        min=0.0,
        max=1.0,
    )
    
    is_ambient: BoolProperty(
        name="Ambient",
        description="",
        default=False,
        update=texture_update_material_layers,
    )
    
    is_diffuse: BoolProperty(
        name="Diffuse",
        description="",
        default=True,
        update=texture_update_material_layers,
    )
    
    is_specular: BoolProperty(
        name="Specular",
        description="",
        default=False,
        update=texture_update_material_layers,
    )
    
    is_ext: BoolProperty(
        name="Ext",
        description="",
        default=False,
        update=texture_update_material_layers,
    )
    
    use_tev: BoolProperty(
        name="Enable TEV",
        description="",
        default=False,
        update=update_tev_links,
    )
    
    konst: FloatVectorProperty(
        name="Konst Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0, 1.0)
    )
    
    color0: FloatVectorProperty(
        name="TEX0 Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0, 1.0)
    )
    
    color1: FloatVectorProperty(
        name="TEX1 Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0, 1.0)
    )
    
    color_tev: BoolProperty(
        name="Enable Color TEV",
        description="",
        default=False,
        update=update_tev_links,
    )
    
    color_op: EnumProperty(
        name="OP",
        items=tev_color_op,
        default="GX_TEV_ADD",
        update=update_texture_data,
    )
    
    color_bias: EnumProperty(
        name="Bias",
        items=tev_bias,
        default="GX_TB_ZERO",
        update=update_texture_data,
    )
    
    color_scale: EnumProperty(
        name="Scale",
        items=tev_scale,
        default="GX_CS_SCALE_1",
        update=update_texture_data,
    )
    
    color_clamp: BoolProperty(
        name="Clamp",
        description="",
        default=True,
        update=update_texture_data,
    )
    
    color_a: EnumProperty(
        name="A",
        items=tev_color_cc,
        default="GX_CC_ZERO",
        update=update_tev_links,
    )
    
    color_b: EnumProperty(
        name="B",
        items=tev_color_cc,
        default="GX_CC_ZERO",
        update=update_tev_links,
    )
    
    color_c: EnumProperty(
        name="C",
        items=tev_color_cc,
        default="GX_CC_ZERO",
        update=update_tev_links,
    )
    
    color_d: EnumProperty(
        name="D",
        items=tev_color_cc,
        default="GX_CC_TEXC",
        update=update_tev_links,
    )
    
    
    alpha_tev: BoolProperty(
        name="Enable Alpha TEV",
        description="",
        default=False,
        update=update_tev_links,
    )
    
    
    alpha_op: EnumProperty(
        name="OP",
        items=tev_alpha_op,
        default="GX_TEV_ADD",
        update=update_texture_data,
    )
    
    alpha_bias: EnumProperty(
        name="Bias",
        items=tev_bias,
        default="GX_TB_ZERO",
        update=update_texture_data,
    )
    
    alpha_scale: EnumProperty(
        name="Scale",
        items=tev_scale,
        default="GX_CS_SCALE_1",
        update=update_texture_data,
    )
    
    alpha_clamp: BoolProperty(
        name="Clamp",
        description="",
        default=True,
        update=update_texture_data,
    )
    
    alpha_a: EnumProperty(
        name="A",
        items=tev_alpha_ca,
        default="GX_CC_ZERO",
        update=update_tev_links,
    )
    
    alpha_b: EnumProperty(
        name="B",
        items=tev_alpha_ca,
        default="GX_CC_ZERO",
        update=update_tev_links,
    )
    
    alpha_c: EnumProperty(
        name="C",
        items=tev_alpha_ca,
        default="GX_CC_ZERO",
        update=update_tev_links,
    )
    
    alpha_d: EnumProperty(
        name="D",
        items=tev_alpha_ca,
        default="GX_CC_TEXA",
        update=update_tev_links,
    )
    
    def on_shader_gen(self):
        update_texture_data(self, HSDTextureProps)
        update_texture_image(self, HSDTextureProps)
        update_tev_links(self, HSDTextureProps)


class HSDMaterialProps(bpy.types.PropertyGroup):
    
    enable_constant: BoolProperty(
        name="Constant Color",
        description="",
        default=False,
        update=texture_update_material_layers,
    )
    
    enable_diffuse: BoolProperty(
        name="Diffuse Color",
        description="",
        default=True,
        update=texture_update_material_layers,
    )
    
    enable_specular: BoolProperty(
        name="Specular Color",
        description="",
        default=False,
        update=texture_update_material_layers,
    )
    
    enable_vertex: BoolProperty(
        name="Vertex Color",
        description="",
        default=False,
        update=texture_update_material_layers,
    )
    
    enable_xlu: BoolProperty(
        name="Transparency",
        description="",
        default=False,
        update=material_update_prop,
    )
    
    disable_z: BoolProperty(
        name="Disable Z-Update (No Preview)",
        description="",
        default=False,
    )
    
    ambient: FloatVectorProperty(
        name="Ambient Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(0.5, 0.5, 0.5, 1.0)
    )
    
    diffuse: FloatVectorProperty(
        name="Diffuse Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0, 1.0)
    )
    
    specular: FloatVectorProperty(
        name="Specular Color",
        subtype='COLOR',
        size=4,
        min=0.0,
        max=1.0,
        default=(1.0, 1.0, 1.0, 1.0)
    )
    
    shininess: FloatProperty(
        name="Specular Power",
        description="The power of the specular shine.",
        default=50.0
    )
    
    alpha: FloatProperty(
        name="Alpha",
        description="The base transparency for the material.",
        default=1.0
    )
    
    culling: EnumProperty(
        name="Cull Mode",
        items=[
            ("NONE",        "None", ""),
            ("FRONT",       "Front",   ""),
            ("BACK",        "Back (Preview Not Supported)",   ""),
        ],
        default="FRONT",
        update=material_update_prop,
    )
    
    textures: bpy.props.CollectionProperty(
        type=HSDTextureProps,
    )
    
    active_texture: bpy.props.IntProperty(
        default=0
    )
    
    xlu_ext: BoolProperty(
        name="Enable",
        description="",
        default=False,
        update=material_update_prop,
    )
    
    flags: IntProperty(
        name="Flags",
        description="",
        default=25,
    )
    
    alphaRef0: IntProperty(
        name="AlphaRef0",
        description="",
        default=0,
    )
    
    alphaRef1: IntProperty(
        name="AlphaRef1",
        description="",
        default=0,
    )
    
    destinationAlpha: IntProperty(
        name="Destination Alpha",
        description="",
        default=0,
    )
    
    blendMode: EnumProperty(
        name="Blend Mode",
        items=gx_blend_mode,
        default="GX_BLEND",
    )
    
    srcFactor: EnumProperty(
        name="Src Factor",
        items=gx_blend_factor,
        default="GX_BL_SRCALPHA",
    )
    
    dstFactor: EnumProperty(
        name="Dst Factor",
        items=gx_blend_factor,
        default="GX_BL_INVSRCALPHA",
    )
    
    blendOp: EnumProperty(
        name="Blend Operation",
        items=gx_logic_op,
        default="GX_LO_SET",
    )
    
    depthFunction: EnumProperty(
        name="Depth Function",
        items=gx_compare,
        default="LEqual",
    )
    
    alphaComp0: EnumProperty(
        name="AlphaComp0",
        items=gx_compare,
        default="Always",
    )
    
    alphaComp1: EnumProperty(
        name="AlphaComp1",
        items=gx_compare,
        default="Always",
    )
    
    alphaOp: EnumProperty(
        name="Alpha Operation",
        items=gx_alpha_op,
        default="And",
    )
    
    def generate_shader(self):
        generate_gx_nodes(self.id_data)
    
    def on_shader_gen(self):
        material_update_texture_layers(self, HSDMaterialProps);
        material_update_prop(self, HSDMaterialProps)
        
        for t in self.textures:
            t.on_shader_gen()

class HSDMeshProps(bpy.types.PropertyGroup):
    export: BoolProperty(
        name="Export",
        default=True,
    )
    