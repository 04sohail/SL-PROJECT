"""Convert MediaPipe .pose clips (ASL Citizen) into small avatar-motion JSON files.
Layout of one frame (K=121 points, normalised so shoulder width = 1, origin = shoulder centre, y down):
  0-16   pose upper body (nose, eyes, ears, mouth, shoulders, elbows, wrists)
  17-37  left hand (21)    38-58 right hand (21)
  59-..  face subset (lips outer/inner, eyes, brows, face oval, nose tip)
"""
import glob, json, os, sys
import numpy as np
from pose_format import Pose

LIPS_O=[61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
LIPS_I=[78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191]
EYE_R=[33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]
EYE_L=[362,398,384,385,386,387,388,466,263,249,390,373,374,380,381,382]
BROW_R=[70,63,105,66,107]; BROW_L=[336,296,334,293,300]
OVAL=[10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
FACE=LIPS_O+LIPS_I+EYE_R+EYE_L+BROW_R+BROW_L+OVAL+[1]
GROUPS={"lips_o":(0,20),"lips_i":(20,40),"eye_r":(40,56),"eye_l":(56,72),"brow_r":(72,77),"brow_l":(77,82),"oval":(82,118),"nose":(118,119)}
NP=17; HAND_L=NP; HAND_R=NP+21; FACE0=NP+42
K=FACE0+len(FACE)

def fill_nan(a):
    T=a.shape[0]
    for k in range(a.shape[1]):
        for c in range(2):
            s=a[:,k,c]; ok=np.where(~np.isnan(s))[0]
            if len(ok)==0: continue
            a[:,k,c]=np.interp(np.arange(T),ok,s[ok])
    return a

def smooth(a,n=5):
    if a.shape[0]<n: return a
    pad=n//2; p=np.pad(a,((pad,pad),(0,0),(0,0)),mode="edge")
    return np.stack([np.median(p[i:i+n],axis=0) for i in range(a.shape[0])])

def load(path):
    p=Pose.read(open(path,"rb").read())
    off={};o=0
    for c in p.header.components: off[c.name]=o; o+=len(c.points)
    d=p.body.data.data[:,0,:,:2].astype(np.float64); cf=p.body.confidence[:,0].astype(np.float64)
    d=d.copy(); d[(cf<0.3)|((d[...,0]==0)&(d[...,1]==0))]=np.nan
    po=off["POSE_LANDMARKS"]; fo=off["FACE_LANDMARKS"]; lo=off["LEFT_HAND_LANDMARKS"]; ro=off["RIGHT_HAND_LANDMARKS"]
    pose=d[:,po:po+17]; face=d[:,[fo+i for i in FACE]]; lh=d[:,lo:lo+21]; rh=d[:,ro:ro+21]
    return pose,lh,rh,face,float(p.body.fps or 30)

def normalise(pose,lh,rh,face):
    sh=np.concatenate([pose[:,11:13]],axis=1)
    ok=~np.isnan(sh).any(axis=(1,2))
    if ok.sum()<3: return None
    ctr=np.median(sh[ok].mean(axis=1),axis=0); w=np.median(np.linalg.norm(sh[ok][:,0]-sh[ok][:,1],axis=1))
    if w<1e-3: return None
    f=lambda x:(x-ctr)/w
    return f(pose),f(lh),f(rh),f(face)

def main(raw,out):
    clips={}
    for f in sorted(glob.glob(os.path.join(raw,"*.pose"))):
        g=os.path.basename(f)[:-5].replace("_"," ")
        try:
            pose,lh,rh,face,fps=load(f); n=normalise(pose,lh,rh,face)
        except Exception as e:
            print("skip",g,e); continue
        if n is None: print("skip",g,"no shoulders"); continue
        clips[g]=(n,fps)
    # hand template from all valid hand frames
    rel=[]
    for (pose,lh,rh,face),_ in clips.values():
        for h in (lh,rh):
            ok=~np.isnan(h).any(axis=(1,2)); 
            if ok.any(): rel.append((h[ok]-h[ok][:,:1]).mean(axis=0))
    tmpl=np.mean(rel,axis=0)
    gp=np.nanmean(np.concatenate([c[0][0] for c in clips.values()]),axis=0); gf=np.nanmean(np.concatenate([c[0][3] for c in clips.values()]),axis=0)
    gp=np.nan_to_num(gp); gf=np.nan_to_num(gf)
    os.makedirs(out,exist_ok=True)
    for g,((pose,lh,rh,face),fps) in clips.items():
        pose=fill_nan(pose.copy()); face=fill_nan(face.copy()); lh=fill_nan(lh.copy()); rh=fill_nan(rh.copy())
        for k in range(pose.shape[1]):
            if np.isnan(pose[:,k]).any(): pose[:,k]=gp[k]
        for k in range(face.shape[1]):
            if np.isnan(face[:,k]).any(): face[:,k]=gf[k]
        for h,wi in ((lh,15),(rh,16)):
            miss=np.isnan(h).any(axis=(1,2))
            if miss.all(): h[:]=pose[:,wi:wi+1]+tmpl[None]
            else:
                h+= (pose[:,wi:wi+1]-h[:,:1])  # attach hand to the arm
        pose,lh,rh,face=[smooth(x) for x in (pose,lh,rh,face)]
        fr=np.concatenate([pose,lh,rh,face],axis=1)
        act=np.where((fr[:,15,1]<1.1)|(fr[:,16,1]<1.1))[0]
        if len(act)>=5: s=max(act[0]-4,0); e=min(act[-1]+5,len(fr)); fr=fr[s:e]
        if np.isnan(fr).any(): print("NaN left in",g); fr=np.nan_to_num(fr)
        json.dump({"gloss":g,"fps":fps,"frames":len(fr),"data":np.round(fr,3).tolist()},open(os.path.join(out,g.replace(" ","_")+".json"),"w"))
        print(g,len(fr),"frames")
    # rest pose = mean of first 4 frames over all clips (pose+face), hands from template at rest wrists
    firsts=np.mean([np.mean(np.concatenate([fill_nan(c[0][0].copy()),np.zeros((len(c[0][0]),42,2)),fill_nan(c[0][3].copy())],axis=1)[:4],axis=0) for c in clips.values()],axis=0)
    rest=firsts.copy()
    sl_=np.sign(rest[11,0]) or 1.0; sr_=-sl_
    rest[13]=[sl_*0.62,1.0]; rest[15]=[sl_*0.58,1.9]; rest[14]=[sr_*0.62,1.0]; rest[16]=[sr_*0.58,1.9]
    rest[HAND_L:HAND_L+21]=rest[15]+tmpl; rest[HAND_R:HAND_R+21]=rest[16]+tmpl
    json.dump({"rest":np.round(rest,3).tolist(),"hand_template":np.round(tmpl,3).tolist()},open(os.path.join(out,"_rest.json"),"w"))
    print("done",len(clips),"signs")
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
