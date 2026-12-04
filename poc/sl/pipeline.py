import hashlib, json, os, re
import numpy as np
from .render import write_video

LIB=os.path.join(os.path.dirname(__file__),"..","library")
WORDS={"hello":"HELLO","hi":"HELLO","you":"YOU","your":"YOUR","can":"CAN","want":"WANT","no":"NO","yes":"YES","please":"PLEASE",
 "help":"HELP","doctor":"DOCTOR","hospital":"HOSPITAL","study":"STUDY","research":"RESEARCH","health":"HEALTH",
 "understand":"UNDERSTAND","name":"NAME","sorry":"SORRY","good":"GOOD","morning":"MORNING","stop":"STOP","email":"EMAIL",
 "decide":"DECIDE","patient":"PATIENT","tell":"TELL","send":"SEND","finish":"FINISH","done":"FINISH","welcome":"WELCOME",
 "fine":"FINE","ok":"OK","okay":"OK","me":"ME","i":"ME","my":"MY","where":"WHERE","when":"WHEN","how":"HOW","join":"JOIN","test":"TEST"}
PHRASES={"thank you":"THANK YOU","thanks":"THANK YOU","not interested":"NOT INTERESTED","opt out":"STOP"}
STOP_WORDS={"a","an","the","to","of","is","are","be","will","do","does","this","that","in","for","and","it","as","at","on","with","if","we","our","so"}

def load_sign(g):
    return np.array(json.load(open(os.path.join(LIB,g.replace(" ","_")+".json")))["data"])
REST=np.array(json.load(open(os.path.join(LIB,"_rest.json")))["rest"])

def translate(text):
    """POC stand-in for the translation step: dictionary lookup. The real product uses an LLM plus per-language grammar rules."""
    plan=[]
    for si,sent in enumerate([s for s in re.split(r"[.!?]+",text) if s.strip()]):
        t=re.sub(r"[^a-z' ]"," ",sent.lower()); t=re.sub(r"\s+"," ",t).strip()
        for ph,g in PHRASES.items(): t=re.sub(r"\b"+ph+r"\b","@"+g.replace(" ","_")+"@",t)
        for w in t.split():
            if w.startswith("@"): plan.append({"word":w.strip("@").replace("_"," ").lower(),"gloss":w.strip("@").replace("_"," "),"sentence":si}); continue
            if w in STOP_WORDS: plan.append({"word":w,"gloss":None,"status":"dropped","sentence":si}); continue
            g=WORDS.get(w)
            plan.append({"word":w,"gloss":g,"sentence":si})
    for p in plan:
        if "status" in p: continue
        p["status"]="found" if p["gloss"] and os.path.exists(os.path.join(LIB,p["gloss"].replace(" ","_")+".json")) else "gap"
    return plan

def ease(t): return t*t*(3-2*t)
def transition(a,b,n=7): return [a+(b-a)*ease((i+1)/(n+1)) for i in range(n)]

def build_frames(plan):
    frames=[];labels=[]
    def add(fs,l): frames.extend(fs); labels.extend([l]*len(fs))
    cur=REST; add([REST]*10,"")
    last_sentence=None
    for p in plan:
        if p["status"]!="found": continue
        if last_sentence is not None and p["sentence"]!=last_sentence:
            add(transition(cur,REST,8),""); add([REST]*6,""); cur=REST
        sign=load_sign(p["gloss"])
        add(transition(cur,sign[0],6),p["gloss"]); add(list(sign),p["gloss"]); cur=sign[-1]; last_sentence=p["sentence"]
    add(transition(cur,REST,10),""); add([REST]*10,"")
    return frames,labels

def generate(text,outdir):
    plan=translate(text)
    key=hashlib.sha1(text.encode()).hexdigest()[:10]
    out=os.path.join(outdir,key+".mp4")
    frames,labels=build_frames(plan)
    write_video(frames,labels,out)
    return plan,key+".mp4",len(frames)/30
