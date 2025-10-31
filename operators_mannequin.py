import bpy
import os
from . import utils

# Importazione Mannequin
class SelectMaleMannequinFileOperator(bpy.types.Operator):
    bl_idname = "object.select_mannequin_file_male"
    bl_label = "Select Male Mannequin"
    filepath: bpy.props.StringProperty(subtype='FILE_PATH')
    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}
    def execute(self, context):
        props = context.scene.custom_properties
        props.male_mannequin_filepath = self.filepath
        self.report({'INFO'}, f"Male mannequin path set: {self.filepath}")
        return {'FINISHED'}

class SelectFemaleMannequinFileOperator(bpy.types.Operator):
    bl_idname = "object.select_mannequin_file_female"
    bl_label = "Select Female Mannequin"
    filepath: bpy.props.StringProperty(subtype='FILE_PATH')
    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}
    def execute(self, context):
        props = context.scene.custom_properties
        props.female_mannequin_filepath = self.filepath
        self.report({'INFO'}, f"Female mannequin path set: {self.filepath}")
        return {'FINISHED'}

class AddNewMaleMannequinOperator(bpy.types.Operator):
    bl_idname = "object.add_new_mannequin_male"
    bl_label = "Add New Male Mannequin"
    def execute(self, context):
        props = context.scene.custom_properties
        path = props.male_mannequin_filepath
        gender = "Male"
        if not path:
            self.report({'ERROR'}, "No Male mannequin file path selected. Click 'Select Male Mannequin' first.")
            return {'CANCELLED'}
        count = sum(1 for obj in bpy.data.objects if obj.name.startswith(gender))
        name = f"{gender}{count + 1}"
        armature = utils.import_mannequin(path, name)
        if not armature:
            self.report({'ERROR'}, f"Failed to import Male from {path}")
            return {'CANCELLED'}
        utils.convert_quaternion_to_euler(armature)
        armature["mannequin_gender"] = gender
        armature["mannequin_percentile"] = ""
        self.report({'INFO'}, f"Imported Male from {path}")
        return {'FINISHED'}

class AddNewFemaleMannequinOperator(bpy.types.Operator):
    bl_idname = "object.add_new_mannequin_female"
    bl_label = "Add New Female Mannequin"
    def execute(self, context):
        props = context.scene.custom_properties
        path = props.female_mannequin_filepath
        gender = "Female"
        if not path:
            self.report({'ERROR'}, "No Female mannequin file path selected. Click 'Select Female Mannequin' first.")
            return {'CANCELLED'}
        count = sum(1 for obj in bpy.data.objects if obj.name.startswith(gender))
        name = f"{gender}{count + 1}"
        armature = utils.import_mannequin(path, name)
        if not armature:
            self.report({'ERROR'}, f"Failed to import Female from {path}")
            return {'CANCELLED'}
        utils.convert_quaternion_to_euler(armature)
        armature["mannequin_gender"] = gender
        armature["mannequin_percentile"] = ""
        self.report({'INFO'}, f"Imported Female from {path}")
        return {'FINISHED'}

# Copia Pose
class CopyMannequinPoseOperator(bpy.types.Operator):
    bl_idname = "object.copy_mannequin_pose"
    bl_label = "Copy Pose from Other Mannequin"
    def execute(self, context):
        selected_objs = [obj for obj in context.selected_objects if obj.type == 'ARMATURE']
        if len(selected_objs) != 2:
            self.report({'ERROR'}, "Please select exactly two mannequins (armatures) to copy the pose.")
            return {'CANCELLED'}
        dest = context.active_object
        if dest not in selected_objs:
            self.report({'ERROR'}, "Active object is not among the selected mannequins.")
            return {'CANCELLED'}
        source = [obj for obj in selected_objs if obj != dest][0]
        bpy.context.view_layer.objects.active = dest
        bpy.ops.object.mode_set(mode='POSE')
        for bone in dest.pose.bones:
            if bone.name in source.pose.bones:
                bone.rotation_euler = source.pose.bones[bone.name].rotation_euler.copy()
        bpy.ops.object.mode_set(mode='OBJECT')
        self.report({'INFO'}, f"Pose copied from {source.name} to {dest.name}.")
        return {'FINISHED'}