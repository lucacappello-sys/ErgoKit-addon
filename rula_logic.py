import bpy
import math
from .rula_data import RULA_TABLE_A, RULA_TABLE_B, RULA_FINAL_SCORE

# Funzioni di punteggio parziale
def rula_upper_arm_from_z(z_deg, shoulder_raised=False, across_body=False):
    a = abs(z_deg)
    if a < 20: s = 1
    elif a < 45: s = 2
    elif a < 90: s = 3
    else: s = 4
    if shoulder_raised: s += 1
    if across_body: s += 1
    return max(1, min(6, s))

def rula_lower_arm_from_z(z_deg):
    a = abs(z_deg)
    if 60 <= a <= 100: return 1
    else: return 2

def rula_wrist_from_z(x_deg, z_deg):
    a = abs(x_deg)
    if 0 <= a <= 2: s = 1
    elif a < 15: s = 2
    else: s = 3
    if (abs(z_deg) > 5): s += 1
    return max(1, min(4, s))

def twits_wrist(y_deg):
    a = abs(y_deg)
    if 0 < a < 50: s = 1
    else: s= 2
    return max(1, min(2,s))

def rula_neck_from_z(z_deg, y_deg, x_deg):
    a = z_deg
    if 0 <= a <= 10: s = 1
    elif a <= 20: s = 2
    elif a > 20: s = 3
    elif a < 0: s = 4
    if (abs(x_deg) > 5): s += 1
    if (abs(y_deg) > 5): s += 1
    return max(1, min(6, s))

def rula_trunk_from_z(z_deg, y_deg, x_deg):
    a = abs(z_deg)
    if a < 5: s = 1
    elif a < 20: s = 2
    elif a < 60: s = 3
    else: s = 4
    if (abs(x_deg) > 5): s += 1
    if (abs(y_deg) > 5): s += 1
    return max(1, min(6, s))

def rula_leg_score(seated=True, balanced=True):
    if seated and balanced: return 1
    else: return 2
    
# Funzioni di lookup e calcolo finale

def get_rula_score_a(upper_arm, lower_arm, wrist, wrist_twist):
    try:
        step1 = RULA_TABLE_A[upper_arm]
        step2 = step1[lower_arm]
        twist_list = step2[wrist]
        twist_index = wrist_twist - 1
        final_score = twist_list[twist_index]
        return final_score
    except KeyError:
        return "Errore: Uno o più punteggi di input non sono validi o fuori dal range della tabella."

def rula_group_A_from_bones(armature, side="Left"):
    upper_bone = f"mixamorig:{side}Arm"
    lower_bone = f"mixamorig:{side}ForeArm"
    hand_bone  = f"mixamorig:{side}Hand"

    pb_u = armature.pose.bones.get(upper_bone)
    pb_l = armature.pose.bones.get(lower_bone)
    pb_w = armature.pose.bones.get(hand_bone)
    
    if not all([pb_u, pb_l, pb_w]):
        # Gestione di un errore più specifico se necessario
        return {"A_score": 0, "subscores": {"upper_arm": 0, "lower_arm": 0, "wrist": 0, "wrist_twist": 0}, 
                "angles_deg": {"upper_arm_Z": 0, "lower_arm_Z": 0, "wrist_X": 0, "wrist_Y": 0, "wrist_Z": 0}}

    z_u = math.degrees(pb_u.rotation_euler.z)
    z_l = math.degrees(pb_l.rotation_euler.z)
    # Assumendo rotazione di polso X per flessione/estensione, Z per deviazione laterale, Y per torsione
    x_w = math.degrees(pb_w.rotation_euler.x)
    w_t = math.degrees(pb_w.rotation_euler.y) 
    z_w = math.degrees(pb_w.rotation_euler.z)

    ua = rula_upper_arm_from_z(z_u)
    la = rula_lower_arm_from_z(z_l)
    wr = rula_wrist_from_z(x_w, z_w)
    wt = twits_wrist(w_t)
    A  = get_rula_score_a(ua, la, wr, wt)

    return {
        "angles_deg": {
            "upper_arm_Z": z_u, "lower_arm_Z": z_l, "wrist_X": x_w, "wrist_Y": w_t, "wrist_Z": z_w
        },
        "subscores": {
            "upper_arm": ua, "lower_arm": la, "wrist": wr, "wrist_twist": wt
        },
        "A_score": A
    }

def get_rula_score_b(neck_score, trunk_score, legs_score):
    if legs_score not in [1, 2]:
        return "Errore: Legs Score deve essere 1 o 2."
    try:
        step1 = RULA_TABLE_B[neck_score]
        legs_list = step1[trunk_score]
        legs_index = legs_score - 1
        final_score = legs_list[legs_index]
        return final_score
    except KeyError:
        return "Errore: Uno o più punteggi (Neck o Trunk) sono fuori dal range della tabella (1-6)."

def rula_group_B_from_bones(armature, legs_state=1):
    neck_bone  = "mixamorig:Neck"
    spine_bone = "mixamorig:Spine"
    pb_n = armature.pose.bones.get(neck_bone)
    pb_s = armature.pose.bones.get(spine_bone)
    if not all([pb_n, pb_s]):
        raise RuntimeError("Missing Neck/Spine bones")

    x_n = math.degrees(pb_n.rotation_euler.x)
    y_n = math.degrees(pb_n.rotation_euler.y)
    z_n = math.degrees(pb_n.rotation_euler.z)
    x_t = math.degrees(pb_s.rotation_euler.x)
    y_t = math.degrees(pb_s.rotation_euler.y)
    z_t = math.degrees(pb_s.rotation_euler.z)

    nk = rula_neck_from_z(z_n, y_n, x_n)
    tr = rula_trunk_from_z(z_t, y_t, x_t)
    B = get_rula_score_b(nk, tr, legs_state)

    return {
        "angles_deg": {"neck_X": x_n, "neck_Y": y_n, "neck_Z": z_n,
                       "trunk_X": x_t, "trunk_Y": y_t, "trunk_Z": z_t},
        "subscores": {"neck": nk, "trunk": tr, "legs": legs_state},
        "B_score": B
    }

def get_rula_score_c(score_A, score_B, muscle_use=False, force_load=False):
    # Clamp per le lookup tables
    A = min(int(score_A), 8)
    B = min(int(score_B), 7)
    try:
        score_C = RULA_FINAL_SCORE[A][B]
    except KeyError:
        return "Errore: Punteggi A o B non validi per la Tabella C."
    if muscle_use:
        score_C += 1
    if force_load:
        score_C += 1
    return score_C

def rula_table_C_compact(A, B, muscle_use=False, force_load=False):
    # Funzione alternativa per il calcolo C
    score = math.ceil((1.2*A + 1.3*B) / 2.5)
    if muscle_use: score += 1
    if force_load: score += 1
    return max(1, min(7, score))