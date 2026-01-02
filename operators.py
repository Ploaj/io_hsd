import bpy
from .shader import generate_gx_nodes
from bpy.props import (
    EnumProperty,
    StringProperty,
)
from bpy_extras.io_utils import ImportHelper, ExportHelper
from bpy.types import Operator
from .skl_importer import import_skl
from .skl_exporter import export_skl

class IMPORT_OT_hsd_skl(Operator, ImportHelper):
    bl_idname = "import_scene.hsd_skl"
    bl_label = "Import Hsd Model"

    filename_ext = ".hsdm"
    filter_glob: StringProperty(
        default="*.hsdm",
        options={'HIDDEN'}
    )

    def execute(self, context):
        import_skl(self.filepath)
        return {'FINISHED'}

class EXPORT_OT_hsd_skl(Operator, ExportHelper):
    bl_idname = "export_scene.hsd_skl"
    bl_label = "Expprt Hsd Model"

    filename_ext = ".hsdm"
    filter_glob: StringProperty(
        default="*.hsdm",
        options={'HIDDEN'}
    )

    def execute(self, context):
        export_skl(self.filepath, context)
        return {'FINISHED'}
    
class HSD_OT_texture_add(bpy.types.Operator):
    bl_idname = "hsd.texture_add"
    bl_label = "Add Texture"

    def execute(self, context):
        obj = context.object
        if not obj:
            return {'CANCELLED'}

        mat = obj.active_material
        if not mat:
            return {'CANCELLED'}
        hsd = mat.hsd
        tex = hsd.textures.add()
        tex.name = f"TEX{len(hsd.textures) - 1}"
        hsd.active_texture = len(hsd.textures) - 1
        
        generate_gx_nodes(mat);
        
        return {'FINISHED'}
    
class HSD_OT_texture_remove(bpy.types.Operator):
    bl_idname = "hsd.texture_remove"
    bl_label = "Remove Texture"

    def execute(self, context):
        obj = context.object
        if not obj:
            return {'CANCELLED'}

        mat = obj.active_material
        if not mat:
            return {'CANCELLED'}
        hsd = mat.hsd
        i = hsd.active_texture

        if hsd.textures:
            hsd.textures.remove(i)
            hsd.active_texture = max(0, i - 1)

        generate_gx_nodes(mat);
        
        return {'FINISHED'}

class HSD_OT_texture_move(bpy.types.Operator):
    bl_idname = "hsd.texture_move"
    bl_label = "Move Texture"

    direction: bpy.props.EnumProperty(
        items=[('UP', "Up", ""), ('DOWN', "Down", "")]
    )

    def execute(self, context):
        obj = context.object
        if not obj:
            return {'CANCELLED'}

        mat = obj.active_material
        if not mat:
            return {'CANCELLED'}
        hsd = mat.hsd
        i = hsd.active_texture
        n = len(hsd.textures)

        if self.direction == 'UP' and i > 0:
            hsd.textures.move(i, i - 1)
            hsd.active_texture -= 1

        elif self.direction == 'DOWN' and i < n - 1:
            hsd.textures.move(i, i + 1)
            hsd.active_texture += 1

        generate_gx_nodes(mat);
        
        return {'FINISHED'}
    

class HSD_OT_AnimTextureAdd(bpy.types.Operator):
    bl_idname = "tex.texture_add"
    bl_label = "Add Texture"
    
    def execute(self, context):
        mat = context.object.active_material
        if not mat or not hasattr(mat, "hsd"):
            self.report({'ERROR'}, "No active material with HSD")
            return {'CANCELLED'}

        hsd = mat.hsd
        tex = hsd.textures[hsd.active_texture]
        
        while len(tex.textures) <= tex.texture_index:
            tex.textures.add()
        return {'FINISHED'}

class HSD_OT_AnimTextureRemove(bpy.types.Operator):
    bl_idname = "tex.texture_remove"
    bl_label = "Remove Texture"

    def execute(self, context):
        obj = context.object
        if not obj:
            return {'CANCELLED'}

        mat = obj.active_material
        if not mat:
            return {'CANCELLED'}
        
        hsd = mat.hsd
        tex = hsd.textures[hsd.active_texture]
        tex.textures.remove(tex.texture_index)
        tex.texture_index -= 1

        generate_gx_nodes(mat);
        
        return {'FINISHED'}

class HSD_OT_shader_gen(bpy.types.Operator):
    bl_idname = "hsd.gen_shader"
    bl_label = "Generate HSD Shader"

    def execute(self, context):
        obj = context.object
        if not obj:
            return {'CANCELLED'}

        mat = obj.active_material
        if not mat:
            return {'CANCELLED'}
        
        generate_gx_nodes(mat);
        
        return {'FINISHED'}