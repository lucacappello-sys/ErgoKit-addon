bl_info = {
    "name": "ergonomicsaddon",
    "author": "Your Name",
    "version": (1, 1),
    "blender": (3, 0, 0),
    "location": "3D View > Ergonomics Tab",
    "description": ("Addon that lets you import male and female mannequins from FBX files, "
                    "auto-updates the selected mannequin's gender and percentile, and mirrors bone rotations "
                    "from one side to the other based on the naming convention. Adds RULA tables for A, B and final C."),
    "warning": "",
    "category": "3D View"
}

import bpy
from . import properties
from . import operators_mannequin
from . import operators_bones
from . import panel
from . import utils

# Lista di tutte le classi da registrare
# L'ordine è importante per l'utilizzo dei PointerProperty e per unregister pulito
classes = (
    properties.CustomProperties,
    operators_mannequin.SelectMaleMannequinFileOperator,
    operators_mannequin.SelectFemaleMannequinFileOperator,
    operators_mannequin.AddNewMaleMannequinOperator,
    operators_mannequin.AddNewFemaleMannequinOperator,
    operators_mannequin.CopyMannequinPoseOperator,
    
    operators_bones.SetGenderOperator,
    operators_bones.SetPercentileOperator,
    operators_bones.SelectBoneOperator,
    operators_bones.ToggleMirrorModeOperator,
    operators_bones.ResetAllBonesOperator,
    operators_bones.ToggleVisibilityOperator,
    operators_bones.SetHandSideOperator,
    operators_bones.SelectHandBoneOperator,
    operators_bones.ComputeRULAFullOperator,
    
    panel.ErgonomicsPanel,
)

def depsgraph_update_handler(depsgraph):
    # La logica dell'handler è spostata qui per mantenere l'accesso a bpy.app.handlers
    utils.depsgraph_update_handler(depsgraph)

def register():
    # Registra classi
    for cls in classes:
        bpy.utils.register_class(cls)
        
    # Assegna Property Group
    bpy.types.Scene.custom_properties = bpy.props.PointerProperty(type=properties.CustomProperties)
    
    # Registra Handler
    if depsgraph_update_handler not in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.append(depsgraph_update_handler)

def unregister():
    # Rimuovi Handler
    if depsgraph_update_handler in bpy.app.handlers.depsgraph_update_post:
        bpy.app.handlers.depsgraph_update_post.remove(depsgraph_update_handler)
        
    # Rimuovi Property Group
    if hasattr(bpy.types, "Scene") and hasattr(bpy.types.Scene, "custom_properties"):
        del bpy.types.Scene.custom_properties
        
    # Rimuovi classi
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()