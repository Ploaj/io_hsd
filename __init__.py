bl_info = {
    "name": "HSD Tools",
    "author": "Ploaj",
    "version": (1, 0, 0),
    "blender": (4, 1, 0),
    "location": "N/A",
    "location": "File > Import",
    "category": "Import-Export",
}

import bpy
from .shader import load_shaders, hsd_texture_frame_handler
from .properties import HSDMaterialProps, HSDSceneProps, HSDTextureEntry, HSDTextureProps, HSDMeshProps
from .ui import HSD_UL_TextureLayerList, HSD_PT_HSDScene, HSD_PT_HSD, HSD_PT_Material, HSD_PT_TextureLayer
from .operators import HSD_OT_shader_gen, HSD_OT_texture_add, HSD_OT_texture_remove, HSD_OT_texture_move, HSD_OT_AnimTextureAdd, HSD_OT_AnimTextureRemove, IMPORT_OT_hsd_skl, EXPORT_OT_hsd_skl

def menu_func_import_skl(self, context):
    self.layout.operator(
        IMPORT_OT_hsd_skl.bl_idname,
        text="Hsd Model (.hsdm)"
    )

def menu_func_export_skl(self, context):
    self.layout.operator(
        EXPORT_OT_hsd_skl.bl_idname,
        text="Hsd Model (.hsdm)"
    )

classes = (
    IMPORT_OT_hsd_skl,
    EXPORT_OT_hsd_skl,

    HSDSceneProps,
    HSDTextureEntry,
    HSDTextureProps,
    HSDMaterialProps,
    HSDMeshProps,
    
    HSD_UL_TextureLayerList,
    
    HSD_OT_shader_gen,
    HSD_OT_texture_add,
    HSD_OT_texture_remove,
    HSD_OT_texture_move,
    HSD_OT_AnimTextureAdd,
    HSD_OT_AnimTextureRemove,
    
    HSD_PT_HSDScene,
    HSD_PT_HSD,
    HSD_PT_Material,
    HSD_PT_TextureLayer,
)

from bpy.app.handlers import persistent
@persistent
def on_load_post(_):
    # Timer guarantees bpy.data is fully unlocked
    bpy.app.timers.register(load_shaders, first_interval=0.0)

def register():
    # bpy.app.timers.register()
    bpy.app.handlers.load_post.append(on_load_post)
    bpy.app.timers.register(load_shaders, first_interval=0.0)

    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.types.Mesh.hsd = bpy.props.PointerProperty(
        type=HSDMeshProps
    )

    bpy.types.Material.hsd = bpy.props.PointerProperty(
        type=HSDMaterialProps
    )
    
    bpy.types.Scene.hsd_settings = bpy.props.PointerProperty(
        type=HSDSceneProps
    )

    bpy.types.TOPBAR_MT_file_import.append(menu_func_import_skl)
    bpy.types.TOPBAR_MT_file_export.append(menu_func_export_skl)
    
    if hsd_texture_frame_handler not in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.append(hsd_texture_frame_handler)


def unregister():
    if hsd_texture_frame_handler in bpy.app.handlers.frame_change_post:
        bpy.app.handlers.frame_change_post.remove(hsd_texture_frame_handler)

    bpy.types.TOPBAR_MT_file_import.remove(menu_func_import_skl)
    bpy.types.TOPBAR_MT_file_export.remove(menu_func_export_skl)

    if hasattr(bpy.types.Material, "hsd"):
        del bpy.types.Material.hsd
        
    if hasattr(bpy.types.Scene, "hsd_settings"):
        del bpy.types.Scene.hsd_settings

    if hasattr(bpy.types.Mesh, "hsd"):
        del bpy.types.Mesh.hsd

    for cls in reversed(classes):
        if cls in bpy.types.__dict__:
            bpy.utils.unregister_class(cls)

    bpy.app.handlers.load_post.remove(on_load_post)