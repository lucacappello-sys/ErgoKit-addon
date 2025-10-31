import bpy
import os
from mathutils import Vector

def hide_cones_by_default(armature):
    for obj in armature.children:
        if obj.name.startswith("eye rotation") or obj.name.startswith("Head Rotation") or obj.name.startswith("MaxEyeRot") or obj.name.startswith("ReachLeft") or obj.name.startswith("ReachRight"):
            obj.hide_viewport = True
            obj.hide_render = False

def convert_quaternion_to_euler(obj):
    if obj.type == 'ARMATURE' and obj.pose:
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='POSE')
        for bone in obj.pose.bones:
            # Per arm/forearm usa ZYX, altrimenti XYZ
            if bone.name in {"mixamorig:LeftArm", "mixamorig:RightArm"}:
                bone.rotation_mode = 'ZYX'
            else:
                bone.rotation_mode = 'XYZ'
        bpy.ops.object.mode_set(mode='OBJECT')

def add_copy_rotation_constraint(armature):
    # Validazioni robuste
    if armature is None:
        raise ValueError("[add_copy_rotation_constraint] armature è None.")
    if armature.type != 'ARMATURE':
        raise ValueError(f"[add_copy_rotation_constraint] '{armature.name}' è di tipo {armature.type}, non ARMATURE.")

    # Assicura la POSE mode
    if bpy.context.view_layer.objects.active != armature:
        bpy.context.view_layer.objects.active = armature
    try:
        bpy.ops.object.mode_set(mode='POSE')
    except Exception:
        pass

    pb = armature.pose.bones
    if pb is None:
        raise RuntimeError("[add_copy_rotation_constraint] pose.bones non disponibile.")

    # Spalle che copiano un po' la rotazione del braccio
    left_shoulder_bone = pb.get("mixamorig:LeftShoulder")
    left_arm_bone = pb.get("mixamorig:LeftArm")
    if left_shoulder_bone and left_arm_bone:
        c = left_shoulder_bone.constraints.new(type='COPY_ROTATION')
        c.target = armature
        c.subtarget = "mixamorig:LeftArm"
        c.owner_space = 'LOCAL'
        c.target_space = 'LOCAL'
        c.use_x = True; c.use_y = False; c.use_z = False
        c.influence = 0.3

    right_shoulder_bone = pb.get("mixamorig:RightShoulder")
    right_arm_bone = pb.get("mixamorig:RightArm")
    if right_shoulder_bone and right_arm_bone:
        c = right_shoulder_bone.constraints.new(type='COPY_ROTATION')
        c.target = armature
        c.subtarget = "mixamorig:RightArm"
        c.owner_space = 'LOCAL'
        c.target_space = 'LOCAL'
        c.use_x = True; c.use_y = False; c.use_z = False
        c.influence = 0.3

    # Disattiva inherit rotation sulle cosce se esistono
    left_up_leg_bone = pb.get("mixamorig:LeftUpLeg")
    right_up_leg_bone = pb.get("mixamorig:RightUpLeg")
    if left_up_leg_bone:
        left_up_leg_bone.bone.use_inherit_rotation = False
    if right_up_leg_bone:
        right_up_leg_bone.bone.use_inherit_rotation = False

    try:
        bpy.ops.object.mode_set(mode='OBJECT')
    except Exception:
        pass

def _find_new_objects(before_set):
    after = set(bpy.data.objects)
    return [obj for obj in after - before_set]

def import_mannequin(filepath, name):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return None

    before = set(bpy.data.objects)
    res = bpy.ops.import_scene.fbx(filepath=filepath)
    if 'FINISHED' not in res:
        print(f"FBX import failed for: {filepath}")
        return None

    new_objs = _find_new_objects(before)
    armature = next((o for o in new_objs if o.type == 'ARMATURE'), None)
    if armature is None:
        cand = [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith('Armature')]
        armature = cand[0] if cand else None

    if armature is None:
        print("No armature found in imported FBX.")
        return None

    armature.name = name
    bpy.context.view_layer.objects.active = armature
    add_copy_rotation_constraint(armature)
    hide_cones_by_default(armature)
    return armature

# Handler e Mirroring

def mirror_changes_handler(depsgraph):
    scene = bpy.context.scene
    props = scene.custom_properties
    active_obj = bpy.context.view_layer.objects.active

    if not (active_obj and active_obj.type == 'ARMATURE' and props.mirror_mode):
        return

    sel_bone_name = props.selected_bone
    if not sel_bone_name:
        return

    bone = active_obj.pose.bones.get(sel_bone_name)
    if not bone:
        print("Mirror changes: bone", sel_bone_name, "not found")
        return

    parts = sel_bone_name.split(":")
    if len(parts) < 2:
        print("Mirror changes: naming convention non riconosciuta per", sel_bone_name)
        return

    prefix = parts[0] + ":"
    bone_base = parts[1]
    
    # Determina l'osso specchiato
    if bone_base.startswith("Left"):
        mirror_bone_base = "Right" + bone_base[4:]
    elif bone_base.startswith("Right"):
        mirror_bone_base = "Left" + bone_base[5:]
    else:
        # L'osso non ha controparte (e.g. Spine, Hips)
        return 

    mirror_bone_name = prefix + mirror_bone_base
    mirror_bone = active_obj.pose.bones.get(mirror_bone_name)
    if not mirror_bone:
        print("Mirror changes: mirror bone", mirror_bone_name, "non trovato")
        return

    # Logica di mirroring (specchiatura su Y e Z)
    rot = bone.rotation_euler.copy()
    rot.y = -rot.y
    rot.z = -rot.z
    mirror_bone.rotation_euler = rot
    # print(f"Mirror changes: {sel_bone_name} specchiato in {mirror_bone_name}") # Commentato per non inondare la console

def depsgraph_update_handler(depsgraph):
    scene = bpy.context.scene
    props = scene.custom_properties
    obj = bpy.context.view_layer.objects.active

    # Auto-update gender and percentile if a mannequin is selected
    if obj and obj.type == 'ARMATURE' and "mannequin_gender" in obj:
        if props.selected_gender != obj["mannequin_gender"]:
            props.selected_gender = obj["mannequin_gender"]
        new_percentile = str(obj.get("mannequin_percentile", ""))
        if props.selected_percentile != new_percentile:
            props.selected_percentile = new_percentile

    # Esegui il mirror changes
    mirror_changes_handler(depsgraph)