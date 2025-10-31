import bpy
from math import degrees

class ErgonomicsPanel(bpy.types.Panel):
    bl_label = "Ergonomics"
    bl_idname = "OBJECT_PT_ergonomics"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Ergonomics'

    def draw(self, context):
        layout = self.layout
        props = context.scene.custom_properties
        
        # ... (Tutto il codice della funzione draw come nello script originale) ...
        # Sezione: Mannequin per Male
        box_male = layout.box()
        box_male.label(text="Male Mannequin")
        row = box_male.row()
        row.operator("object.select_mannequin_file_male", text="Select Male Mannequin")
        box_male.prop(props, "male_mannequin_filepath", text="")
        box_male.operator("object.add_new_mannequin_male", text="Add New Male Mannequin")

        # Sezione: Mannequin per Female
        box_female = layout.box()
        box_female.label(text="Female Mannequin")
        row = box_female.row()
        row.operator("object.select_mannequin_file_female", text="Select Female Mannequin")
        box_female.prop(props, "female_mannequin_filepath", text="")
        box_female.operator("object.add_new_mannequin_female", text="Add New Female Mannequin")

        layout.separator(factor=2.0)
        if context.active_object:
            layout.label(text="Mannequin Transform:")
            layout.prop(context.active_object, "location", text="Location")
            layout.prop(context.active_object, "rotation_euler", text="Rotation")
            if context.active_object.type == 'ARMATURE' and "mannequin_gender" in context.active_object:
                gender_info = context.active_object.get("mannequin_gender", "")
                percentile_info = context.active_object.get("mannequin_percentile", "N/A")
                layout.label(text=f"Mannequin Info: Gender: {gender_info}, Percentile: {percentile_info}")

            layout.separator(factor=2.0)
            layout.operator("object.copy_mannequin_pose", text="Copy Pose from Other Mannequin")

            layout.separator(factor=2.0)
            layout.label(text="Percentile:")
            row = layout.row()
            row.operator("object.set_percentile", text="5%ile").percentile = "5"
            row.operator("object.set_percentile", text="50%ile").percentile = "50"
            row.operator("object.set_percentile", text="95%ile").percentile = "95"

            layout.separator(factor=2.0)
            layout.label(text="Bone Selection:")
            row = layout.row()
            op = row.operator("object.select_bone", text="Neck", depress=(props.selected_bone == "mixamorig:Neck"))
            op.bone_name = "mixamorig:Neck"
            row = layout.row()
            op = row.operator("object.select_bone", text="Left Shoulder", depress=(props.selected_bone == "mixamorig:LeftShoulder"))
            op.bone_name = "mixamorig:LeftShoulder"
            op = row.operator("object.select_bone", text="Spine", depress=(props.selected_bone == "mixamorig:Spine"))
            op.bone_name = "mixamorig:Spine"
            op = row.operator("object.select_bone", text="Right Shoulder", depress=(props.selected_bone == "mixamorig:RightShoulder"))
            op.bone_name = "mixamorig:RightShoulder"

            row = layout.row()
            op = row.operator("object.select_bone", text="Left Arm", depress=(props.selected_bone == "mixamorig:LeftArm"))
            op.bone_name = "mixamorig:LeftArm"
            op = row.operator("object.select_bone", text="Right Arm", depress=(props.selected_bone == "mixamorig:RightArm"))
            op.bone_name = "mixamorig:RightArm"

            row = layout.row()
            op = row.operator("object.select_bone", text="Left ForeArm", depress=(props.selected_bone == "mixamorig:LeftForeArm"))
            op.bone_name = "mixamorig:LeftForeArm"
            op = row.operator("object.select_bone", text="Right ForeArm", depress=(props.selected_bone == "mixamorig:RightForeArm"))
            op.bone_name = "mixamorig:RightForeArm"

            row = layout.row()
            op = row.operator("object.select_bone", text="Left Hand", depress=(props.selected_bone == "mixamorig:LeftHand"))
            op.bone_name = "mixamorig:LeftHand"
            op = row.operator("object.select_bone", text="Right Hand", depress=(props.selected_bone == "mixamorig:RightHand"))
            op.bone_name = "mixamorig:RightHand"

            row = layout.row()
            op = row.operator("object.select_bone", text="Hips", depress=(props.selected_bone == "mixamorig:Hips"))
            op.bone_name = "mixamorig:Hips"

            row = layout.row()
            op = row.operator("object.select_bone", text="Left Up Leg", depress=(props.selected_bone == "mixamorig:LeftUpLeg"))
            op.bone_name = "mixamorig:LeftUpLeg"
            op = row.operator("object.select_bone", text="Right Up Leg", depress=(props.selected_bone == "mixamorig:RightUpLeg"))
            op.bone_name = "mixamorig:RightUpLeg"

            row = layout.row()
            op = row.operator("object.select_bone", text="Left Leg", depress=(props.selected_bone == "mixamorig:LeftLeg"))
            op.bone_name = "mixamorig:LeftLeg"
            op = row.operator("object.select_bone", text="Right Leg", depress=(props.selected_bone == "mixamorig:RightLeg"))
            op.bone_name = "mixamorig:RightLeg"

            row = layout.row()
            op = row.operator("object.select_bone", text="Left Foot", depress=(props.selected_bone == "mixamorig:LeftFoot"))
            op.bone_name = "mixamorig:LeftFoot"
            op = row.operator("object.select_bone", text="Right Foot", depress=(props.selected_bone == "mixamorig:RightFoot"))
            op.bone_name = "mixamorig:RightFoot"

            layout.separator(factor=2.0)
            layout.label(text="Bone Rotation:")
            bone_sel = context.active_object.pose.bones.get(props.selected_bone) if context.active_object and context.active_object.pose else None
            if bone_sel:
                layout.prop(bone_sel, "rotation_euler", text="")

            layout.separator(factor=2.0)
            layout.operator("object.toggle_mirror_mode", text="Mirror Changes", depress=props.mirror_mode)

            layout.separator(factor=2.0)
            layout.operator("object.reset_all_bones", text="Reset All Bones")

            #Visibility Cones and Spheres Section
            layout.separator(factor=2.0)
            layout.label(text="Visibility Toggles:")
            row = layout.row() 
            row.operator("object.toggle_visibility", text="Toggle EyeRotation").cone_base_name = "eye rotation"
            row.operator("object.toggle_visibility", text="Toggle MaxEyeRotation").cone_base_name = "MaxEyeRot"
            row.operator("object.toggle_visibility", text="Toggle HeadRotation").cone_base_name = "Head Rotation"
            
            layout.separator(factor=1.0)
            layout.label(text="Reachability Toggles:")
            row = layout.row()  
            row.operator("object.toggle_visibility", text="Toggle ReachLeft").cone_base_name = "ReachLeft"
            row.operator("object.toggle_visibility", text="Toggle ReachRight").cone_base_name = "ReachRight"

            # Hand Selection Section
            layout.separator(factor=2.0)
            layout.label(text="Hand Selection:")
            layout.label(text="Select Hand Side:")
            row = layout.row()
            row.operator("object.set_hand_side", text="Left",  depress=(props.hand_side=="Left")).side = "Left"
            row.operator("object.set_hand_side", text="Right", depress=(props.hand_side=="Right")).side = "Right"

            layout.separator(factor=1.0)
            layout.label(text="Finger Selection:")
            layout.label(text="Base Phalanges:")
            side = props.hand_side
            prefix = f"mixamorig:{side}Hand"
            fingers = [
                ("Thumb", "Thumb1"), ("Index", "Index1"), ("Middle", "Middle1"),
                ("Ring", "Ring1"), ("Pinky", "Pinky1")
            ]
            row = layout.row(align=True)
            for finger_label, finger_suffix in fingers:
                bone_name = prefix + finger_suffix
                row.operator("object.select_hand_bone",
                             text=finger_label,
                             depress=(props.selected_hand_bone==bone_name)
                            ).hand_bone_name = bone_name

            layout.label(text="Intermediate Phalanges:")
            row = layout.row(align=True)
            for finger_label, finger_suffix in fingers:
                bone_name = prefix + finger_suffix[:-1] + "2"
                row.operator("object.select_hand_bone",
                             text=finger_label,
                             depress=(props.selected_hand_bone==bone_name)
                            ).hand_bone_name = bone_name

            layout.label(text="Distal Phalanges:")
            row = layout.row(align=True)
            for finger_label, finger_suffix in fingers:
                bone_name = prefix + finger_suffix[:-1] + "3"
                row.operator("object.select_hand_bone",
                             text=finger_label,
                             depress=(props.selected_hand_bone==bone_name)
                            ).hand_bone_name = bone_name

            layout.separator(factor=1.0)
            layout.label(text=f"Selected Hand Bone: {props.selected_hand_bone}")
            if props.selected_hand_bone:
                hand_bone = context.active_object.pose.bones.get(props.selected_hand_bone) if context.active_object and context.active_object.pose else None
                if hand_bone:
                    layout.label(text="Hand Bone Rotation:")
                    r_e = hand_bone.rotation_euler
                    layout.label(text=f"X={degrees(r_e.x):.2f}°, Y={degrees(r_e.y):.2f}°, Z={degrees(r_e.z):.2f}°")
                    layout.prop(hand_bone, "rotation_euler", text="")
            
            # === RULA UI ===
            layout.separator(factor=2.0)
            layout.label(text="RULA – Compute:")

            # Parametri calcolo full
            row = layout.row(align=True)
            col = row.column(align=True)
            col.label(text="Side:")
            col2 = row.column(align=True)
            col2.prop(props, "rulaA_side_ui", text="")

            row2 = layout.row(align=True)
            row2.prop(props, "rulaC_muscle_use", text="Muscle use")
            row2.prop(props, "rulaC_force_load", text="Force/load")

            row3 = layout.row(align=True)
            row3.label(text="Legs state (1/2):")
            row3.prop(props, "rulaB_legs_score", text="")

            # Pulsante unico per A+B+C
            op = layout.operator("object.compute_rula_full", text="Compute Full RULA (A+B+C)")
            op.side = props.rulaA_side_ui
            op.muscle_use = props.rulaC_muscle_use
            op.force_load = props.rulaC_force_load
            op.legs_state = props.rulaB_legs_score if props.rulaB_legs_score in (1,2) else 1

            # Legacy info breve
            if props.rulaA_last >= 0:
                layout.label(text=f"Last A score: {props.rulaA_last}")
                if props.rulaA_detail:
                    layout.label(text=props.rulaA_detail)

            # === TABELLINA RULA A ===
            if props.rulaA_show:
                box = layout.box()
                box.label(text=f"RULA – Tabella A  ({props.rulaA_side_ui})")

                header = box.row(align=True)
                header.label(text="Segmento")
                header.label(text="Angoli (°)")
                header.label(text="Sottopunteggio")

                r = box.row(align=True)
                r.label(text="Upper Arm")
                r.label(text=f"Z={props.rulaA_angle_u_z:.1f}")
                r.label(text=str(props.rulaA_upper_arm_score))

                r = box.row(align=True)
                r.label(text="Lower Arm")
                r.label(text=f"Z={props.rulaA_angle_l_z:.1f}")
                r.label(text=str(props.rulaA_lower_arm_score))

                r = box.row(align=True)
                r.label(text="Wrist")
                r.label(text=f"X={props.rulaA_angle_w_x:.1f}, Z={props.rulaA_angle_w_z:.1f}")
                r.label(text=str(props.rulaA_wrist_score))

                r = box.row(align=True)
                r.label(text="Wrist Twist")
                r.label(text=f"Y={props.rulaA_angle_w_y:.1f}")
                r.label(text=str(props.rulaA_wrist_twist_score))

                box.separator(factor=1.0)
                total = box.row(align=True)
                total.label(text="Totale A")
                total.label(text="")
                total.label(text=str(props.rulaA_total))

            # === TABELLINA RULA B ===
            if props.rulaB_show:
                boxB = layout.box()
                boxB.label(text="RULA – Tabella B")

                header = boxB.row(align=True)
                header.label(text="Segmento")
                header.label(text="Angoli (°)")
                header.label(text="Sottopunteggio")

                r = boxB.row(align=True)
                r.label(text="Neck")
                r.label(text=f"X={props.rulaB_angle_n_x:.1f}, Y={props.rulaB_angle_n_y:.1f}, Z={props.rulaB_angle_n_z:.1f}")
                r.label(text=str(props.rulaB_neck_score))

                r = boxB.row(align=True)
                r.label(text="Trunk")
                r.label(text=f"X={props.rulaB_angle_t_x:.1f}, Y={props.rulaB_angle_t_y:.1f}, Z={props.rulaB_angle_t_z:.1f}")
                r.label(text=str(props.rulaB_trunk_score))

                r = boxB.row(align=True)
                r.label(text="Legs")
                r.label(text=f"state={props.rulaB_legs_score}")
                r.label(text="—")

                boxB.separator(factor=1.0)
                totalB = boxB.row(align=True)
                totalB.label(text="Totale B")
                totalB.label(text="")
                totalB.label(text=str(props.rulaB_total))

            # === FINALE C ===
            if props.rulaC_show:
                boxC = layout.box()
                boxC.label(text="RULA – Punteggio Finale (C)")
                row = boxC.row(align=True)
                row.label(text=f"A={props.rulaA_total}")
                row.label(text=f"B={props.rulaB_total}")
                row.label(text=f"Muscle use={'Yes' if props.rulaC_muscle_use else 'No'}")
                row.label(text=f"Force/load={'Yes' if props.rulaC_force_load else 'No'}")

                boxC.separator(factor=1.0)
                r = boxC.row(align=True)
                r.label(text="C (Final)")
                r.label(text=str(props.rulaC_total))