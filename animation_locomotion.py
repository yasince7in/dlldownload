"""Plan ground-plane locomotion for existing in-place rig actions."""
import math

def plan(object_name, waypoints, speed=1.4, fps=30):
    if not isinstance(object_name,str) or not object_name:
        raise ValueError("Missing object")
    if type(fps) is not int or not 1<=fps<=60:
        raise ValueError("Invalid fps")
    if type(speed) not in (int,float) or not math.isfinite(speed) or not 0.1<=speed<=12:
        raise ValueError("Invalid speed")
    if not 2<=len(waypoints)<=1000:
        raise ValueError("Invalid waypoint count")
    points=[]
    for p in waypoints:
        if len(p)!=3 or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>10000 for v in p):
            raise ValueError("Invalid waypoint")
        points.append(tuple(p))
    keys=[]
    segments=[]
    frame=0
    yaw=None
    for a,b in zip(points,points[1:]):
        dx,dy,dz=(b[i]-a[i] for i in range(3))
        distance=math.hypot(dx,dy)
        if abs(dz)>1e-6 or distance<1e-6:
            raise ValueError("Only nonzero level-ground segments supported")
        heading=math.atan2(-dx,dy)
        if yaw is not None:
            heading=yaw+math.atan2(math.sin(heading-yaw),math.cos(heading-yaw))
        if yaw is None:
            keys.append({"time":0,"position":list(a),"rotation":[0,0,heading]})
        else:
            turn=math.ceil(abs(heading-yaw)/math.pi*fps)
            if turn:
                frame+=turn
                keys.append({"time":frame/fps,"position":list(a),"rotation":[0,0,heading]})
        yaw=heading
        frames=max(1,math.ceil(distance/speed*fps))
        segments.append({"start":frame/fps,"duration":frames/fps,"speed":distance*fps/frames})
        frame+=frames
        if frame>600*fps:
            raise ValueError("Path exceeds 600 seconds")
        keys.append({"time":frame/fps,"position":list(b),"rotation":[0,0,yaw]})
    return {"track":{"object":object_name,"keys":keys},"segments":segments,"duration":frame/fps}
