import re, collections, urllib.parse, subprocess, os
g = collections.defaultdict(list)
for l in open('files.txt'):
    l = l.strip(); m = re.match(r'.*/\d+-(.+)\.pose$', l)
    if m: g[m.group(1)].append(l)
vocab = ["HELLO","YOU","CAN","WANT","NO","YES","PLEASE","THANK YOU","HELP","DOCTOR","HOSPITAL","STUDY","RESEARCH","HEALTH","UNDERSTAND","NAME","SORRY","GOOD","MORNING","STOP","NOT INTERESTED","EMAIL","DECIDE","PATIENT","TELL","SEND","FINISH","WELCOME","FINE","OK","ME","MY","YOUR","WHERE","WHEN","HOW","JOIN","TEST"]
os.makedirs('raw', exist_ok=True)
for v in vocab:
    f = sorted(g[v])[0]
    out = f"raw/{v.replace(' ','_')}.pose"
    if os.path.exists(out): continue
    url = "https://huggingface.co/datasets/SorensenAI/asl-citizen-poses/resolve/main/" + urllib.parse.quote(f)
    r = subprocess.run(["curl", "-sfL", "-o", out, url])
    print(v, "ok" if r.returncode == 0 else "FAIL", os.path.getsize(out) if os.path.exists(out) else 0, flush=True)
