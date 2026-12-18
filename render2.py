import json,ast
def cut(s,n): s=str(s); return s if len(s)<=n else s[:n]+' …[truncated]'
def obs_text(o):
    try: o=ast.literal_eval(o) if isinstance(o,str) else o
    except Exception: return str(o)
    if isinstance(o,dict): return '\n'.join(str(r.get('content','')) for r in o.get('results',[]))
    return str(o)
def calls_text(c):
    try: c=ast.literal_eval(c) if isinstance(c,str) else c
    except Exception: return str(c)
    out=[]
    for x in c or []:
        a=x.get('arguments',{}); out.append(a.get('keystrokes',json.dumps(a)) if isinstance(a,dict) else str(a))
    return '\n'.join(out)
def render(path, with_msg=True, cap=20000):
    t=json.load(open(path,encoding='utf-8')); st=t['steps']
    u=st[0]['message']; i=u.find('Task Description'); task=u[i:] if i>=0 else u[-2500:]
    parts=[]
    for x in st[1:]:
        if x['source']!='agent': continue
        m=f"MESSAGE: {x.get('message','')}\n" if with_msg and x.get('message') else ''
        parts.append(f"[agent step {x['step_id']}]\n{m}COMMANDS:\n{calls_text(x.get('tool_calls'))}\nOUTPUT:\n{cut(obs_text(x.get('observation')),3000)}")
    body='\n\n'.join(parts); head='TASK:\n'+cut(task,2500)+'\n\nTRAJECTORY:\n'
    room=cap-len(head)
    if len(body)>room: body=body[:5000]+'\n\n…[middle omitted]…\n\n'+body[-(room-5100):]
    return head+body
