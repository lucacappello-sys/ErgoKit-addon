import bpy
from math import degrees
from . import rula_logic
from . import properties

# Gestione Ossa/Mannequin
class SetGenderOperator(bpy.types.Operator):
    bl_idname = "object.set_gender"
    bl_label = "Set Gender"
    gender: bpy.props.StringProperty()
    def execute(self, context):
        context.scene.custom_properties.selected_gender = self.gender
        self.report({'INFO'}, f"Gender set to {self.gender}")
        return {'FINISHED'}

class SetPercentileOperator(bpy.types.Operator):
    bl_idname = "object.set_percentile"
    bl_label = "Set Percentile"
    percentile: bpy.props.StringProperty()
    def execute(self, context):
        selected_percentile = int(self.percentile)
        obj = context.active_object
        if obj and obj.type == 'ARMATURE' and "mannequin_gender" in obj:
            gender = obj["mannequin_gender"]
        else:
            gender = context.scene.custom_properties.selected_gender

        # Logica di scala
        if gender == "Male":
            scale_factors = { 95: (0.960, 0.960, 0.960), 50: (0.900, 0.900, 0.900), 5: (0.840, 0.840, 0.840) }
        elif gender == "Female":
            scale_factors = { 95: (1.020, 1.020, 1.020), 50: (0.960, 0.960, 0.960), 5: (0.900, 0.900, 0.900) }
        else:
            self.report({'ERROR'}, "Gender not set")
            return {'CANCELLED'}

        if selected_percentile in scale_factors:
            scale_factor = scale_factors[selected_percentile]
            obj.scale = scale_factor
            obj["mannequin_percentile"] = self.percentile
        else:
            self.report({'ERROR'}, "Percentile not supported")
        return {'FINISHED'}

class SelectBoneOperator(bpy.types.Operator):
    bl_idname = "object.select_bone"
    bl_label = "Select Bone"
    bone_name: bpy.props.StringProperty()
    def execute(self, context):
        context.scene.custom_properties.selected_bone = self.bone_name
        properties.update_bone_properties(self, context)
        self.report({'INFO'}, f"Bone selected: {self.bone_name}")
        return {'FINISHED'}

class ToggleMirrorModeOperator(bpy.types.Operator):
    bl_idname = "object.toggle_mirror_mode"
    bl_label = "Mirror Changes"
    def execute(self, context):
        props = context.scene.custom_properties
        props.mirror_mode = not props.mirror_mode
        self.report({'INFO'}, f"Mirror mode {'enabled' if props.mirror_mode else 'disabled'}")
        return {'FINISHED'}

class ResetAllBonesOperator(bpy.types.Operator):
    bl_idname = "object.reset_all_bones"
    bl_label = "Reset All Bones"
    def execute(self, context):
        armature = context.active_object
        if not (armature and armature.type == 'ARMATURE'):
            self.report({'ERROR'}, "No armature selected or active object is not an armature.")
            return {'CANCELLED'}
        bpy.context.view_layer.objects.active = armature
        # Esegue 3 iterazioni per assicurarsi che i vincoli vengano rispettati
        for _ in range(3): 
            bpy.ops.object.mode_set(mode='POSE')
            for bone in armature.pose.bones:
                bone.rotation_euler = (0.0, 0.0, 0.0)
        bpy.ops.object.mode_set(mode='OBJECT')
        self.report({'INFO'}, "All bone rotations have been reset to zero (3 iterations).")
        return {'FINISHED'}

class ToggleVisibilityOperator(bpy.types.Operator):
    bl_idname = "object.toggle_visibility"
    bl_label = "Toggle Visibility"
    cone_base_name: bpy.props.StringProperty()
    def execute(self, context):
        obj = context.active_object
        if obj and obj.children:
            for child in obj.children:
                if child.name.startswith(self.cone_base_name):
                    child.hide_viewport = not child.hide_viewport
                    child.hide_render = not child.hide_render
        else:
            self.report({'ERROR'}, "No active object or children not found")
        return {'FINISHED'}

# Hand Selection
class SetHandSideOperator(bpy.types.Operator):
    bl_idname = "object.set_hand_side"
    bl_label = "Set Hand Side"
    side: bpy.props.StringProperty()
    def execute(self, context):
        context.scene.custom_properties.hand_side = self.side
        context.scene.custom_properties.selected_hand_bone = ""
        self.report({'INFO'}, f"Hand side set to {self.side}")
        return {'FINISHED'}

class SelectHandBoneOperator(bpy.types.Operator):
    bl_idname = "object.select_hand_bone"
    bl_label = "Select Hand Bone"
    hand_bone_name: bpy.props.StringProperty()
    def execute(self, context):
        context.scene.custom_properties.selected_hand_bone = self.hand_bone_name
        self.report({'INFO'}, f"Hand bone selected: {self.hand_bone_name}")
        return {'FINISHED'}

# Calcolo RULA
class ComputeRULAFullOperator(bpy.types.Operator):
    bl_idname = "object.compute_rula_full"
    bl_label = "Compute Full RULA (A+B+C)"
    side: bpy.props.EnumProperty(items=[("Left","Left",""),("Right","Right","")], default="Left")
    legs_state: bpy.props.IntProperty(name="Legs", description="1 = seated/balanced, 2 = otherwise", default=1, min=1, max=2)
    muscle_use: bpy.props.BoolProperty(name="Muscle use", default=False)
    force_load: bpy.props.BoolProperty(name="Force/load", default=False)
    
    def execute(self, context):
        arm = context.active_object
        if not (arm and arm.type == 'ARMATURE'):
            self.report({'ERROR'}, "Select a mannequin armature.")
            return {'CANCELLED'}

        props = context.scene.custom_properties

        # --- A ---
        Ares = rula_logic.rula_group_A_from_bones(arm, self.side)
        props.rulaA_last = int(Ares["A_score"])
        props.rulaA_detail = (
            f"{self.side}: UA={Ares['subscores']['upper_arm']} "
            f"(Z={Ares['angles_deg']['upper_arm_Z']:.1f}°), "
            f"LA={Ares['subscores']['lower_arm']} "
            f"(Z={Ares['angles_deg']['lower_arm_Z']:.1f}°), "
            f"Wrist={Ares['subscores']['wrist']} "
            f"(X={Ares['angles_deg']['wrist_X']:.1f}°, "
            f"Y={Ares['angles_deg']['wrist_Y']:.1f}°, "
            f"Z={Ares['angles_deg']['wrist_Z']:.1f}°)  →  A={Ares['A_score']}"
        )
        props.rulaA_side_ui = self.side
        props.rulaA_angle_u_z = float(Ares["angles_deg"]["upper_arm_Z"])
        props.rulaA_angle_l_z = float(Ares["angles_deg"]["lower_arm_Z"])
        props.rulaA_angle_w_x = float(Ares["angles_deg"]["wrist_X"])
        props.rulaA_angle_w_y = float(Ares["angles_deg"]["wrist_Y"])
        props.rulaA_angle_w_z = float(Ares["angles_deg"]["wrist_Z"])
        props.rulaA_upper_arm_score = int(Ares["subscores"]["upper_arm"])
        props.rulaA_lower_arm_score = int(Ares["subscores"]["lower_arm"])
        props.rulaA_wrist_score = int(Ares["subscores"]["wrist"])
        props.rulaA_wrist_twist_score = int(Ares["subscores"]["wrist_twist"])
        props.rulaA_total = int(Ares["A_score"])
        props.rulaA_show = True

        # --- B ---
        Bres = rula_logic.rula_group_B_from_bones(arm, legs_state=self.legs_state)
        props.rulaB_angle_n_x = float(Bres["angles_deg"]["neck_X"])
        props.rulaB_angle_n_y = float(Bres["angles_deg"]["neck_Y"])
        props.rulaB_angle_n_z = float(Bres["angles_deg"]["neck_Z"])
        props.rulaB_angle_t_x = float(Bres["angles_deg"]["trunk_X"])
        props.rulaB_angle_t_y = float(Bres["angles_deg"]["trunk_Y"])
        props.rulaB_angle_t_z = float(Bres["angles_deg"]["trunk_Z"])
        props.rulaB_neck_score = int(Bres["subscores"]["neck"])
        props.rulaB_trunk_score = int(Bres["subscores"]["trunk"])
        props.rulaB_legs_score = int(Bres["subscores"]["legs"])
        props.rulaB_total = int(Bres["B_score"])
        props.rulaB_show = True

        # --- C ---
        C = rula_logic.get_rula_score_c(props.rulaA_total, props.rulaB_total, self.muscle_use, self.force_load)
        props.rulaC_muscle_use = bool(self.muscle_use)
        props.rulaC_force_load = bool(self.force_load)
        props.rulaC_total = int(C) if isinstance(C, int) else 0
        props.rulaC_show = True

        self.report({'INFO'}, f"RULA A={props.rulaA_total}, B={props.rulaB_total}, C={props.rulaC_total}")
        return {'FINISHED'}