"""Finite teaching example; no runtime model-checking infrastructure."""
from collections import deque
from itertools import product
import json, random
CAP=3
ACTIONS=("put0","put1","get")
START=((None,)*CAP,0,0)
def spec(q,a):
    if a=="get":
        return (q[1:],("ok",q[0])) if q else (q,("empty",))
    if len(q)==CAP:return q,("full",)
    return q+(int(a[-1]),),("ok",)
def ring(s,a,mutant=False):
    buf,head,n=s
    if a=="get":
        if not n:return s,("empty",)
        arr=list(buf);value=arr[head];arr[head]=None
        new_head=1 if mutant and head==CAP-1 and n==CAP else (head+1)%CAP
        return (tuple(arr),new_head,n-1),("ok",value)
    if n==CAP:return s,("full",)
    arr=list(buf);arr[(head+n)%CAP]=int(a[-1])
    return (tuple(arr),head,n+1),("ok",)
def invariant(s,q):
    buf,h,n=s
    if len(buf)!=CAP or not 0<=h<CAP or not 0<=n<=CAP or n!=len(q):return False
    logical=tuple(buf[(h+i)%CAP] for i in range(n))
    unused=tuple(buf[(h+i)%CAP] for i in range(n,CAP))
    return logical==q and all(x in (0,1) for x in logical) and all(x is None for x in unused)
def step(s,q,a,mutant):
    ns,got=ring(s,a,mutant)
    nq,want=spec(q,a)
    return ns,nq,(got==want and invariant(ns,nq))
def check(mutant=False):
    if not invariant(START,()):raise RuntimeError("bad initial state")
    todo=deque([(START,(),())]);seen={(START,())};checks=0
    while todo:
        s,q,path=todo.popleft()
        for a in ACTIONS:
            checks+=1
            ns,nq,ok=step(s,q,a,mutant)
            if not ok:return dict(pass_=False,states=len(seen),transitions=checks,counterexample=list(path+(a,)),expected=list(nq),actual=ns)
            if (ns,nq) not in seen:
                seen.add((ns,nq));todo.append((ns,nq,path+(a,)))
    return dict(pass_=True,states=len(seen),transitions=checks,counterexample=None)
def random_trials(length,mutant,seed=740,count=24):
    rng=random.Random(seed);failed=0;checks=0;first=None
    for _ in range(count):
        s,q=START,()
        for i in range(length):
            a=rng.choice(ACTIONS)
            checks+=1
            ns,nq,ok=step(s,q,a,mutant)
            if not ok:
                failed+=1
                if first is None:first=i+1
                # Draw unused suffix to preserve the fixed schedule across variants.
                for _ in range(length-i-1):rng.choice(ACTIONS)
                break
            s,q=ns,nq
    return dict(traces=count,horizon=length,failures=failed,executed_transitions=checks,first_failure_step=first)
def result():
    return {"good":check(),"mutant":check(True),
            "random_short_good":random_trials(6,False),"random_short_mutant":random_trials(6,True),
            "random_long_good":random_trials(12,False),"random_long_mutant":random_trials(12,True)}
if __name__=="__main__":
    print(json.dumps(result(),indent=2,sort_keys=True))
