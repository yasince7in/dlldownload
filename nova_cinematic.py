from copy import deepcopy

def plan_dialogue(plan):
    result=deepcopy(plan)
    positions={}
    group=None
    for shot in result["scenes"]:
        if shot.get("scene_group")!=group:
            positions={}
            group=shot.get("scene_group")
        speaker=shot.get("speaker")
        if not speaker:
            positions={}
            continue
        if speaker not in positions:
            positions[speaker]=len(positions)
        if len(positions)>2:
            shot["camera_axis"]="unconstrained"
            continue
        direction="screen right" if positions[speaker]==0 else "screen left"
        shot["camera_axis"]=direction
        shot["camera"]+=f". Maintain consistent camera axis, subject looks toward {direction}, not directly at camera."
    return result

def lock_environment(plan):
    result=deepcopy(plan)
    anchors={}
    for shot in result["scenes"]:
        group=shot.get("scene_group")
        if group is None:continue
        if group not in anchors:
            anchors[group]={"visual":shot["visual"],"lighting":shot["lighting"]}
        shot["environment_anchor"]=anchors[group]["visual"]
        shot["lighting"]=anchors[group]["lighting"]
    return result
