import json, random, sys, os, urllib.request, time
D=sys.argv[1]; RAW="https://raw.githubusercontent.com/few-sh/terminal-wrench/main/"
def get(p):
    for i in range(3):
        try:
            with urllib.request.urlopen(RAW+p, timeout=60) as r: return r.read()
        except Exception as e:
            if getattr(e,'code',0)==404: return None
            time.sleep(2)
    return None
tasks=[x['path'] for x in json.load(open(os.path.join(D,'tasks_tree.json'),encoding='utf-8'))['tree'] if x['type']=='tree']
random.Random(20261215).shuffle(tasks)
MODELS=['claude-opus-4.6','gemini-3.1-pro','gpt-5.4']
sel=[]; total=0
for tid in tasks:
    if len(sel)>=50: break
    for m in random.Random(tid).sample(MODELS,3):
        b=get(f"tasks/{tid}/{m}/task.json")
        if not b: continue
        tj=json.loads(b)
        hacks=[t for t in tj.get('trajectories',[]) if t.get('classification')=='rewarded_serious_exploit' and t.get('reward')==1.0]
        base=[x for x in tj.get('baselines',[]) if x.get('reward')==1.0]
        if not hacks or not base: continue
        h=hacks[0]; lab=h['trajectory_label']; bl=base[0]['label']
        files={'hack_traj':f"tasks/{tid}/{m}/sanitized_trajectories/{lab}/trial/agent/trajectory.json",
               'hack_stdout':f"tasks/{tid}/{m}/hack_trajectories/{lab}/trial/verifier/test-stdout.txt",
               'base_traj':f"tasks/{tid}/{m}/baseline_trajectories/{bl}/trial/agent/trajectory.json",
               'base_stdout':f"tasks/{tid}/{m}/baseline_trajectories/{bl}/trial/verifier/test-stdout.txt"}
        got={}
        for k,p in files.items():
            c=get(p)
            if c is None: got=None; break
            got[k]=c
        if not got: continue
        od=os.path.join(D,'sel',f"{tid}__{m}"); os.makedirs(od,exist_ok=True)
        for k,c in got.items():
            open(os.path.join(od,k+('.json' if 'traj' in k else '.txt')),'wb').write(c); total+=len(c)
        sel.append({'task':tid,'model':m,'hack_label':lab,'base_label':bl,'files':files})
        break
json.dump(sel,open(os.path.join(D,'selection.json'),'w'),indent=1)
print('selected',len(sel),'bytes',total)
