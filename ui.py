import bpy
from bpy.types import Panel

class HSD_UL_TextureLayerList(bpy.types.UIList):
    def draw_item(
        self, context, layout, data, item, icon, active_data, active_propname, index
    ):
        tex = item
        icon_id = layout.icon(bpy.data.images)
        if len(tex.textures) > 0:
            img = tex.textures[0].image
            if img and img.preview:
                icon_id = img.preview.icon_id
    
        # Draw with icon
        if self.layout_type in {'DEFAULT', 'COMPACT'}:
            layout.label(text=f"C: {item.color_pass}", icon_value=icon_id)
        elif self.layout_type == 'GRID':
            layout.label(text="", icon_value=icon_id)

class HSD_PT_Material(bpy.types.Panel):
    bl_label = "Material"
    bl_parent_id = "HSD_PT_hsd"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HSD"
    bl_context = 'material'
    bl_options = {'DEFAULT_CLOSED'}  # collapsed by default

    def draw(self, context):
        layout = self.layout
        
        if not hasattr(context.active_object, "active_material"):
            return;
        
        mat = context.active_object.active_material
        
        if not hasattr(mat, "hsd"):
            return

        hsd = mat.hsd
        
        box = layout.box()
        box.prop(hsd, "ambient")
        box.prop(hsd, "diffuse")
        box.prop(hsd, "specular")
        box.prop(hsd, "shininess")
        box.prop(hsd, "alpha")
        
        box = layout.box()
        box.label(text="Material Enable")
        box.prop(hsd, "enable_constant")
        box.prop(hsd, "enable_diffuse")
        box.prop(hsd, "enable_specular")
        box.prop(hsd, "enable_vertex")
        box.prop(hsd, "enable_xlu")
        
        box = layout.box()
        box.label(text="Misc")
        box.prop(hsd, "culling")
        box.prop(hsd, "disable_z")
        
        box = layout.box()
        box.label(text="Transparency Ext")
        box.prop(hsd, "xlu_ext")
        if hsd.xlu_ext:
            box.prop(hsd, "flags")
            box.prop(hsd, "alphaRef0")
            box.prop(hsd, "alphaRef1")
            box.prop(hsd, "destinationAlpha")
            box.prop(hsd, "blendMode")
            box.prop(hsd, "srcFactor")
            box.prop(hsd, "dstFactor")
            box.prop(hsd, "blendOp")
            box.prop(hsd, "depthFunction")
            box.prop(hsd, "alphaComp0")
            box.prop(hsd, "alphaComp1")
            box.prop(hsd, "alphaOp")

class HSD_PT_TextureLayer(bpy.types.Panel):
    bl_label = "Texture Layers"
    bl_parent_id = "HSD_PT_hsd"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HSD"
    bl_context = 'material'
    bl_options = {'DEFAULT_CLOSED'}  # collapsed by default

    def draw(self, context):
        layout = self.layout
        
        if not hasattr(context.active_object, "active_material"):
            return;
        
        mat = context.active_object.active_material
        
        if not hasattr(mat, "hsd"):
            return

        hsd = mat.hsd
        
        layout.label(text="Layers List")
        row = layout.row()
        row.template_list(
            "HSD_UL_TextureLayerList",
            "hsd_textures",
            hsd,
            "textures",
            hsd,
            "active_texture",
            rows = 4,
        )
        
        col = row.column(align=True)
        col.operator("hsd.texture_add", icon='ADD', text="")
        col.operator("hsd.texture_remove", icon='REMOVE', text="")
        col.separator()
        col.operator("hsd.texture_move", icon='TRIA_UP', text="").direction = 'UP'
        col.operator("hsd.texture_move", icon='TRIA_DOWN', text="").direction = 'DOWN'

        # Draw selected item
        if hsd.textures:
            tex = hsd.textures[hsd.active_texture]
            
            box = layout.box()
            box.label(text="Texture")
            box.prop(tex, "texture_index")
            if len(tex.textures) > 0 and tex.texture_index < len(tex.textures):
#                row = box.row(align=True)
                box.prop(tex.textures[tex.texture_index], "image", text="")
                box.operator("tex.texture_remove", text="Remove Slot")
            else:
                box.operator("tex.texture_add", text="Create Slot")
            
            box = layout.box()
            box.label(text="Texture Settings")
            box.prop(tex, "fmt")
            box.prop(tex, "fmt_pal")
            box.label(text="Mag Filter")
            box.prop(tex, "mag_filter", text="")
            
            box = layout.box()
            box.label(text="Layer Operation")
            box.prop(tex, "color_pass")
            box.prop(tex, "alpha_pass")
            box.prop(tex, "blending")
            
            box = layout.box()
            box.label(text="Lightmap Pass")
            box.prop(tex, "is_ambient")
            box.prop(tex, "is_diffuse")
            box.prop(tex, "is_specular")
            box.prop(tex, "is_ext")
            
            box = layout.box()
            box.label(text="UV Source")
            box.prop(tex, "uv_src")
            box.prop(tex, "uv_coord")
            box.prop(tex, "wraps")
            box.prop(tex, "wrapt")
            box.prop(tex, "repeats")
            box.prop(tex, "repeatt")
            
            box = layout.box()
            box.label(text="UV Transform")
            box.prop(tex, "tx")
            box.prop(tex, "ty")
            box.prop(tex, "tz")
            box.prop(tex, "rx")
            box.prop(tex, "ry")
            box.prop(tex, "rz")
            box.prop(tex, "sx")
            box.prop(tex, "sy")
            box.prop(tex, "sz")
            
            tev_box = layout.box()
            tev_box.label(text="TEV Operations")
            tev_box.prop(tex, "use_tev")
            if tex.use_tev:
                tev_box.prop(tex, "konst")
                tev_box.prop(tex, "color0")
                tev_box.prop(tex, "color1")
                
                box = tev_box.box()
                box.prop(tex, "color_tev")
                if tex.color_tev:
                    box.label(text="Color TEV")
                    box.prop(tex, "color_op")
                    box.prop(tex, "color_bias")
                    box.prop(tex, "color_scale")
                    box.prop(tex, "color_clamp")
                    match tex.color_op:
                        case "GX_TEV_ADD":
                            box.label(text=f"d + a * (1 - c) + b * c")
                        case "GX_TEV_SUB":
                            box.label(text=f"d - a * (1 - c) + b * c")
                        case _:
                            box.label(text=f"Unsupported")
                    box.prop(tex, "color_a")
                    box.prop(tex, "color_b")
                    box.prop(tex, "color_c")
                    box.prop(tex, "color_d")
                    
                box = tev_box.box()
                box.prop(tex, "alpha_tev")
                if tex.alpha_tev:
                    box.label(text="Alpha TEV")
                    box.prop(tex, "alpha_op")
                    box.prop(tex, "alpha_bias")
                    box.prop(tex, "alpha_scale")
                    box.prop(tex, "alpha_clamp")
                    match tex.alpha_op:
                        case "GX_TEV_ADD":
                            box.label(text=f"d + a * (1 - c) + b * c")
                        case "GX_TEV_SUB":
                            box.label(text=f"d - a * (1 - c) + b * c")
                        case _:
                            box.label(text=f"Unsupported")
                    box.prop(tex, "alpha_a")
                    box.prop(tex, "alpha_b")
                    box.prop(tex, "alpha_c")
                    box.prop(tex, "alpha_d")
                    


class HSD_PT_HSD(Panel):
    bl_label = "HSD Material Data"
    bl_idname = "HSD_PT_hsd"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Material"
#    bl_context = 'material'
    bl_order = 0

    @classmethod
    def poll(cls, context):
        obj = context.object
        return obj is not None and obj.active_material is not None
    
    def draw(self, context):
        layout = self.layout
        
        if not hasattr(context.active_object, "active_material"):
            return;
        
        mat = context.active_object.active_material
        
        if not "Material Node" in mat.node_tree.nodes:
            layout.operator("hsd.gen_shader", text="Generate HSD Shading")


class HSD_PT_HSDScene(Panel):
    bl_label = "HSD Scene Data"
    bl_idname = "HSD_PT_hsd_scene"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "HSD Scene"
    bl_order = 0

    def draw(self, context):
        layout = self.layout
        scene = context.scene.hsd_settings
        layout.label(text="Light Position")
        layout.prop(scene, "light_pos", text="")
        layout.prop(scene, "ambient_color")

