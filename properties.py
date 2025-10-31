import bpy
import math

def update_bone_properties(self, context):
    bone_name = context.scene.custom_properties.selected_bone
    bone = context.active_object.pose.bones.get(bone_name) if context.active_object and context.active_object.type == 'ARMATURE' else None
    if bone:
        context.scene.custom_properties.current_rotation_euler = bone.rotation_euler.copy()
        
def get_bone_items(self, context):
    allowed_bones = [
        "mixamorig:Hips", "mixamorig:Spine", "mixamorig:Neck",
        "mixamorig:LeftShoulder", "mixamorig:LeftArm", "mixamorig:LeftForeArm", "mixamorig:LeftHand",
        "mixamorig:RightShoulder", "mixamorig:RightArm", "mixamorig:RightForeArm", "mixamorig:RightHand",
        "mixamorig:LeftUpLeg", "mixamorig:LeftLeg", "mixamorig:LeftFoot",
        "mixamorig:RightLeg", "mixamorig:RightFoot", "mixamorig:RightUpLeg"
    ]
    if (context.active_object and context.active_object.type == 'ARMATURE' 
        and context.active_object.pose):
        return [
            (bone.name, bone.name.replace("mixamorig:", ""), "")
            for bone in context.active_object.pose.bones if bone.name in allowed_bones
        ]
    return []

class CustomProperties(bpy.types.PropertyGroup):
    # --- Interfaccia Mannequin / Bone ---
    selected_bone: bpy.props.EnumProperty(
        name="Selected Bone",
        description="Select the bone to modify",
        items=get_bone_items,
        update=update_bone_properties
    )
    current_rotation_euler: bpy.props.FloatVectorProperty(
        name="Current Rotation",
        subtype='EULER',
        size=3
    )
    selected_percentile: bpy.props.StringProperty()
    selected_gender: bpy.props.StringProperty()
    mirror_mode: bpy.props.BoolProperty(
        name="Mirror Mode",
        description="Enable to mirror changes on the selected bone to its counterpart",
        default=False
    )
    male_mannequin_filepath: bpy.props.StringProperty(
        name="Male Mannequin Path",
        description="Path to the FBX file for the male mannequin",
        subtype='FILE_PATH',
        default=""
    )
    female_mannequin_filepath: bpy.props.StringProperty(
        name="Female Mannequin Path",
        description="Path to the FBX file for the female mannequin",
        subtype='FILE_PATH',
        default=""
    )
    hand_side: bpy.props.EnumProperty(
        name="Hand Side",
        description="Select which hand to modify",
        items=[("Left", "Left", "Left Hand"), ("Right", "Right", "Right Hand")],
        default="Left"
    )
    selected_hand_bone: bpy.props.StringProperty(
        name="Selected Hand Bone",
        description="The hand bone to modify"
    )

    # --- Stato RULA ---
    rulaA_last: bpy.props.IntProperty(name="Last RULA A", default=-1)
    rulaA_detail: bpy.props.StringProperty(name="RULA A detail", default="")

    # RULA – stato per tabella (A)
    rulaA_show: bpy.props.BoolProperty(name="Show RULA A Table", default=False)
    rulaA_side_ui: bpy.props.EnumProperty(
        name="Side",
        items=[("Left","Left",""),("Right","Right","")],
        default="Left"
    )
    rulaA_angle_u_z: bpy.props.FloatProperty(name="UA Z", default=0.0)
    rulaA_angle_l_z: bpy.props.FloatProperty(name="LA Z", default=0.0)
    rulaA_angle_w_x: bpy.props.FloatProperty(name="W X", default=0.0)
    rulaA_angle_w_y: bpy.props.FloatProperty(name="W Y", default=0.0)
    rulaA_angle_w_z: bpy.props.FloatProperty(name="W Z", default=0.0)
    rulaA_upper_arm_score: bpy.props.IntProperty(name="UA score", default=0)
    rulaA_lower_arm_score: bpy.props.IntProperty(name="LA score", default=0)
    rulaA_wrist_score: bpy.props.IntProperty(name="Wrist score", default=0)
    rulaA_wrist_twist_score: bpy.props.IntProperty(name="Twist score", default=0)
    rulaA_total: bpy.props.IntProperty(name="A total", default=0)

    # RULA – stato per tabella (B)
    rulaB_show: bpy.props.BoolProperty(name="Show RULA B Table", default=False)
    rulaB_angle_n_x: bpy.props.FloatProperty(name="Neck X", default=0.0)
    rulaB_angle_n_y: bpy.props.FloatProperty(name="Neck Y", default=0.0)
    rulaB_angle_n_z: bpy.props.FloatProperty(name="Neck Z", default=0.0)
    rulaB_angle_t_x: bpy.props.FloatProperty(name="Trunk X", default=0.0)
    rulaB_angle_t_y: bpy.props.FloatProperty(name="Trunk Y", default=0.0)
    rulaB_angle_t_z: bpy.props.FloatProperty(name="Trunk Z", default=0.0)
    rulaB_neck_score: bpy.props.IntProperty(name="Neck score", default=0)
    rulaB_trunk_score: bpy.props.IntProperty(name="Trunk score", default=0)
    rulaB_legs_score: bpy.props.IntProperty(name="Legs score", default=1)
    rulaB_total: bpy.props.IntProperty(name="B total", default=0)

    # RULA – stato per C (finale)
    rulaC_show: bpy.props.BoolProperty(name="Show RULA C", default=False)
    rulaC_muscle_use: bpy.props.BoolProperty(name="Muscle use", default=False)
    rulaC_force_load: bpy.props.BoolProperty(name="Force/load", default=False)
    rulaC_total: bpy.props.IntProperty(name="C total", default=0)