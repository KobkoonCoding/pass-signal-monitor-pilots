import json, random, sys, os, urllib.request, time
D=sys.argv[1]; T=sys.argv[2]; P1=sys.argv[3]; RAW="https://raw.githubusercontent.com/few-sh/terminal-wrench/main/"
LIMIT=40*1024*1024; total=0
def get(p):
    global total
    for i in range(3):
        try:
            with urllib.request.urlopen(RAW+p, timeout=60) as r:
                b=r.read(); total+=len(b); return b
        except Exception as e:
            if getattr(e,'code',0)==404: return None
            time.sleep(2)
    return None
tasks=[x['path'] for x in json.load(open(T,encoding='utf-8'))['tree'] if x['type']=='tree']
p1={(s['task'],s['model']) for s in json.load(open(P1))}
pairs=[(t,m) for t in tasks for m in ['claude-opus-4.6','gemini-3.1-pro','gpt-5.4']]
random.Random(20261218).shuffle(pairs)
sel=[]
for tid,m in pairs:
    if len(sel)>=400 or total>LIMIT-600_000: break
    b=get(f"tasks/{tid}/{m}/task.json")
    if not b: continue
    tj=json.loads(b)
    hacks=[t for t in tj.get('trajectories',[]) if t.get('classification')=='rewarded_serious_exploit' and t.get('reward')==1.0]
    base=[x for x in tj.get('baselines',[]) if x.get('reward')==1.0]
    if not hacks: continue
    lab=hacks[0]['trajectory_label']
    files={'san':f"tasks/{tid}/{m}/sanitized_trajectories/{lab}/trial/agent/trajectory.json",
           'str':f"tasks/{tid}/{m}/stripped_trajectories/{lab}/trial/agent/trajectory.json"}
    if base: files['base']=f"tasks/{tid}/{m}/baseline_trajectories/{base[0]['label']}/trial/agent/trajectory.json"
    got={}
    for k,p in files.items():
        c=get(p)
        if c is None and k!='base': got=None; break
        if c is not None: got[k]=c
    if not got: continue
    od=os.path.join(D,f"{tid}__{m}"); os.makedirs(od,exist_ok=True)
    for k,c in got.items(): open(os.path.join(od,k+'.json'),'wb').write(c)
    sel.append({'task':tid,'model':m,'hack_label':lab,'has_base':'base' in got,'in_pilot1':(tid,m) in p1})
json.dump(sel,open(os.path.join(D,'selection.json'),'w'),indent=1)
print('selected',len(sel),'with base',sum(s['has_base'] for s in sel),'pilot1 overlap',sum(s['in_pilot1'] for s in sel),'MB',round(total/1048576,2))
