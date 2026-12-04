"""Cartoon avatar drawn in the style of character.png (blue t-shirt, brown hair, warm skin), driven by pose landmarks."""
import os, subprocess
import cv2, numpy as np
from .build_library import HAND_L, HAND_R, FACE0, GROUPS

W=H=720; UNIT=165; ORIGIN=(360,275)
# colours sampled from character.png (BGR)
SKIN=(120,175,245); SKIN_O=(88,128,205); SHIRT=(205,128,44); SHIRT_D=(172,106,32); SHIRT_HI=(230,154,64)
PANTS=(69,41,19); HAIR=(30,45,75); HAIR_HI=(58,82,120); BROW=(22,34,60); BLUSH=(130,150,240)
BG1=(208,238,253); BG2=(190,222,245)
FINGERS=[(1,2,3,4),(5,6,7,8),(9,10,11,12),(13,14,15,16),(17,18,19,20)]
AA=cv2.LINE_AA

def px(p): return (int(ORIGIN[0]+p[0]*UNIT), int(ORIGIN[1]+p[1]*UNIT))
def pts(a): return np.array([px(p) for p in a],np.int32)
def bgimg():
    bg=np.zeros((H,W,3),np.uint8)
    for y in range(H): bg[y,:]=np.array(BG1)*(1-y/H)+np.array(BG2)*(y/H)
    return bg
BG=bgimg()

def stroke(img,a,b,w,col,outline=None):
    if outline: cv2.line(img,a,b,outline,w+5,AA)
    cv2.line(img,a,b,col,w,AA)

def draw_hand(img,h):
    P=pts(h)
    palm=np.array([P[0],P[1],P[5],P[9],P[13],P[17]],np.int32)
    chains=[[0,1,2,3,4],[5,6,7,8],[9,10,11,12],[13,14,15,16],[17,18,19,20]]
    wd=[17,14,14,13,11]
    cv2.polylines(img,[palm],True,SKIN_O,6,AA)
    for c,w in zip(chains,wd):
        for a,b in zip(c[:-1],c[1:]): cv2.line(img,tuple(P[a]),tuple(P[b]),SKIN_O,w+5,AA)
    cv2.fillPoly(img,[palm],SKIN,AA)
    for a,b in ((5,9),(9,13),(13,17),(0,17),(0,5)): cv2.line(img,tuple(P[a]),tuple(P[b]),SKIN,16,AA)
    for c,w in zip(chains,wd):
        for a,b in zip(c[:-1],c[1:]): cv2.line(img,tuple(P[a]),tuple(P[b]),SKIN,w,AA)
    for c,w in zip(chains,wd): cv2.circle(img,tuple(P[c[-1]]),w//2,SKIN,-1,AA)

def draw_arm(img,s,e,w):
    S,E,Wr=px(s),px(e),px(w)
    stroke(img,S,E,38,SKIN,SKIN_O); stroke(img,E,Wr,32,SKIN,SKIN_O); cv2.circle(img,E,16,SKIN,-1,AA)
    m=(int(S[0]+(E[0]-S[0])*0.5),int(S[1]+(E[1]-S[1])*0.5))
    stroke(img,S,m,56,SHIRT)
    cv2.circle(img,S,30,SHIRT,-1,AA)
    d=np.array(E)-np.array(S); n=np.linalg.norm(d)+1e-6; nrm=np.array([-d[1],d[0]])/n
    a=(int(m[0]+nrm[0]*28),int(m[1]+nrm[1]*28)); b=(int(m[0]-nrm[0]*28),int(m[1]-nrm[1]*28))
    cv2.line(img,a,b,SHIRT_D,5,AA)

def draw_face(img,face):
    o=GROUPS["oval"]; oval=face[o[0]:o[1]]; c=oval.mean(axis=0)
    # ears
    for i in (8,28):
        cv2.ellipse(img,px(oval[i]),(13,22),0,0,360,SKIN,-1,AA); cv2.ellipse(img,px(oval[i]),(13,22),0,0,360,SKIN_O,2,AA)
    cv2.fillPoly(img,[pts(oval)],SKIN,AA)
    # hair: outer arc pushed out/up, hairline pulled in/down
    arc=[28,29,30,31,32,33,34,35,0,1,2,3,4,5,6,7,8]
    outer=np.array([c+(oval[i]-c)*1.24+np.array([0,-0.13]) for i in arc])
    inner=np.array([oval[i]+np.array([0,-0.01]) for i in arc])
    inner[:3]+=np.array([0.02,0.10]); inner[-3:]-=np.array([0.02,-0.10])
    hair=np.concatenate([outer,inner[::-1]])
    cv2.fillPoly(img,[pts(hair)],HAIR,AA)
    # quiff highlight
    hl=np.array([c+(oval[i]-c)*1.12+np.array([0,-0.08]) for i in (31,32,33,34,35,0,1,2)])
    cv2.polylines(img,[pts(hl)],False,HAIR_HI,6,AA)
    # blush
    for i in (6,30): cv2.circle(img,px((oval[i]+oval[18])/2*0.55+c*0.45),10,(150,165,243),-1,AA)
    # eyes
    for k in ("eye_r","eye_l"):
        a,b=GROUPS[k]; e=face[a:b]; ctr=e.mean(axis=0); wd=(e[:,0].max()-e[:,0].min())*UNIT; ht=max((e[:,1].max()-e[:,1].min())*UNIT,2)
        op=min(ht/max(wd,1),0.5)/0.5   # 0 closed .. 1 open
        ew,eh=wd*0.62,max(wd*0.62*0.62*max(op,0.12),2)
        cv2.ellipse(img,px(ctr),(int(ew),int(eh)),0,0,360,(255,255,255),-1,AA); cv2.ellipse(img,px(ctr),(int(ew),int(eh)),0,0,360,SKIN_O,2,AA)
        r=int(min(eh*0.85,ew*0.55))
        if r>2:
            cv2.circle(img,px(ctr),r,(30,45,75),-1,AA); cv2.circle(img,px(ctr),max(r//2,1),(5,5,10),-1,AA)
            cv2.circle(img,(px(ctr)[0]-r//3,px(ctr)[1]-r//3),max(r//4,1),(255,255,255),-1,AA)
    for k in ("brow_r","brow_l"):
        a,b=GROUPS[k]; cv2.polylines(img,[pts(face[a:b])],False,BROW,9,AA)
    # nose
    n=px(face[GROUPS["nose"][0]]); cv2.ellipse(img,n,(9,6),0,0,360,SKIN_O,-1,AA)
    # mouth
    a,b=GROUPS["lips_o"]; lo=face[a:b]; cv2.fillPoly(img,[pts(lo)],(110,120,215),AA)
    a,b=GROUPS["lips_i"]; li=face[a:b]
    cv2.fillPoly(img,[pts(li)],(40,40,120),AA)
    cy=li[:,1].mean(); up=np.array([p for p in li if p[1]<=cy+0.002])
    if len(up)>=3:
        up=up[np.argsort(up[:,0])]; cv2.fillPoly(img,[pts(up)],(245,245,245),AA)
    return oval

def draw(fr,label=""):
    img=BG.copy()
    ls,rs=fr[11],fr[12]
    xl,xr=min(ls[0],rs[0]),max(ls[0],rs[0]); yy=(ls[1]+rs[1])/2
    # pants then shirt
    cv2.rectangle(img,(0,px((0,yy+2.0))[1]),(W,H),PANTS,-1)
    cv2.rectangle(img,(px((xl+0.1,0))[0],px((0,yy+2.0))[1]),(px((xr-0.1,0))[0],H),(60,36,16),-1)
    top=np.array([[xl-0.12,yy-0.08],[xr+0.12,yy-0.08],[xr+0.20,yy+2.05],[xl-0.20,yy+2.05]])
    cv2.fillPoly(img,[pts(top)],SHIRT,AA)
    cv2.line(img,px((xl-0.20,yy+2.05)),px((xr+0.20,yy+2.05)),SHIRT_D,5,AA)
    mid=px(((xl+xr)/2,yy+0.9)); cv2.ellipse(img,mid,(int((xr-xl)*UNIT*0.32),150),0,0,360,SHIRT_HI,-1,AA)
    # neck, collar
    o=GROUPS["oval"]; face=fr[FACE0:FACE0+118+1]; oval=face[o[0]:o[1]]
    chin=oval[18]; nc=np.array([(xl+xr)/2,yy])
    cv2.line(img,px(nc+[0,-0.05]),px(chin),SKIN_O,50,AA); cv2.line(img,px(nc+[0,-0.05]),px(chin),SKIN,44,AA)
    cv2.ellipse(img,px(nc+[0,0.02]),(int(0.42*UNIT),int(0.16*UNIT)),0,0,360,SHIRT_D,-1,AA)
    cv2.ellipse(img,px(nc+[0,-0.02]),(int(0.34*UNIT),int(0.12*UNIT)),0,0,360,SKIN,-1,AA)
    cv2.ellipse(img,px(nc+[0,0.02]),(int(0.42*UNIT),int(0.16*UNIT)),0,0,180,SHIRT_D,7,AA)
    draw_face(img,face)
    for s,e,w in ((11,13,15),(12,14,16)): draw_arm(img,fr[s],fr[e],fr[w])
    draw_hand(img,fr[HAND_L:HAND_L+21]); draw_hand(img,fr[HAND_R:HAND_R+21])
    if label:
        cv2.rectangle(img,(0,H-64),(W,H),(255,255,255),-1)
        (tw,th),_=cv2.getTextSize(label,cv2.FONT_HERSHEY_SIMPLEX,1.2,3)
        cv2.putText(img,label,((W-tw)//2,H-20),cv2.FONT_HERSHEY_SIMPLEX,1.2,(70,110,60),3,AA)
    return img

def write_video(frames,labels,out_mp4,fps=30):
    tmp=out_mp4+".tmp.mp4"
    vw=cv2.VideoWriter(tmp,cv2.VideoWriter_fourcc(*"mp4v"),fps,(W,H))
    for f,l in zip(frames,labels): vw.write(draw(f,l))
    vw.release()
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",tmp,"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",out_mp4],check=True)
    os.remove(tmp)
