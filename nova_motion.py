import json
from pathlib import Path

def estimate(video, output):
    import cv2
    import numpy as np
    cap=cv2.VideoCapture(str(video))
    records=[]
    try:
        ok,frame=cap.read()
        if not ok:raise ValueError("Unreadable video")
        fps=cap.get(cv2.CAP_PROP_FPS)
        if not np.isfinite(fps) or fps<=0:raise ValueError("Invalid FPS")
        prev=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
        cumulative=np.eye(3)
        records.append({"frame":0,"valid":True,"matrix":cumulative[:2].tolist()})
        while True:
            ok,frame=cap.read()
            if not ok:break
            gray=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
            pts=cv2.goodFeaturesToTrack(prev,maxCorners=500,qualityLevel=.01,minDistance=8)
            valid=False;ratio=0.
            if pts is not None and len(pts)>=8:
                nxt,status,_=cv2.calcOpticalFlowPyrLK(prev,gray,pts,None)
                if nxt is not None and status is not None:
                    back,bs,_=cv2.calcOpticalFlowPyrLK(gray,prev,nxt,None)
                    if back is not None and bs is not None:
                        keep=(status.ravel()==1)&(bs.ravel()==1)&(np.linalg.norm(pts-back,axis=2).ravel()<1.5)
                        if keep.sum()>=8:
                            mat,inliers=cv2.estimateAffinePartial2D(pts[keep],nxt[keep],method=cv2.RANSAC,ransacReprojThreshold=2.5)
                            if mat is not None and inliers is not None:
                                ratio=float(inliers.mean())
                                valid=ratio>=.5 and int(inliers.sum())>=8 and np.isfinite(mat).all()
                                if valid:cumulative=np.vstack([mat,[0,0,1]])@cumulative
            records.append({"frame":len(records),"valid":bool(valid),"inlier_ratio":ratio,"matrix":cumulative[:2].tolist()})
            prev=gray
    finally:cap.release()
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps({"fps":fps,"frames":records},allow_nan=False),encoding="utf-8")
    return output
