"""Exact finite decision problem, not a fitted model of Synthesis 003."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb
import json
from pathlib import Path
# H=0 biased measurement, H=1 inversion. Correcting the wrong world costs 3.
# Failing to correct an inversion costs 1; correct decisions cost zero.
# channels: probability of reading 1 under H=0, H=1, price per observation
CHANNELS={"insensitive":(F("0.5"),F("0.5"),F("0.02")),
          "reference":(F("0.35"),F("0.65"),F("0.02")),
          "active":(F("0.15"),F("0.85"),F("0.02"))}
PRIOR=F(1,2)
def risk(p):return min(p,3*(1-p))
def action(p):return "correct" if 3*(1-p)<p else "hold"
def posterior(p,channel,obs):
    a,b,_=channel
    if not obs:a,b=1-a,1-b
    mass=(1-p)*a+p*b
    return mass,p*b/mass if mass else F(0)
def fixed_risk(p,channel,n):
    a,b,_=channel
    total=F(0)
    for k in range(n+1):
        x=(1-p)*comb(n,k)*a**k*(1-a)**(n-k)
        y=p*comb(n,k)*b**k*(1-b)**(n-k)
        total+=min(y,3*x)
    return total
def evsi(p,channel,n):return risk(p)-fixed_risk(p,channel,n)
def planner(channels):
    @lru_cache(None)
    def choose(p,remaining):
        best=(risk(p),"stop")
        if remaining:
            for name,ch in channels.items():
                cost=ch[2]
                for obs in (0,1):
                    mass,q=posterior(p,ch,obs)
                    if mass:cost+=mass*choose(q,remaining-1)[0]
                if cost<best[0]:best=(cost,name)
        return best
    return choose
def main():
    result={}
    for name,ch in CHANNELS.items():
        result[name]=[dict(n=n,risk=float(fixed_risk(PRIOR,ch,n)),
          evsi=float(evsi(PRIOR,ch,n)),net_value=float(evsi(PRIOR,ch,n)-n*ch[2])) for n in (0,1,2,3,4,6,12,24,48,96)]
    policies={}
    for name,channels in {
        "equal_cost":CHANNELS,
        "expensive_probe":{**CHANNELS,"active":(*CHANNELS["active"][:2],F("0.35"))},
        "uninformative_probe":{**CHANNELS,"active":(F("0.5"),F("0.5"),F("0.02"))}
    }.items():
        choose=planner(channels)
        policies[name]=[dict(budget=n,expected_total_loss=float(choose(PRIOR,n)[0]),first=choose(PRIOR,n)[1]) for n in range(7)]
    # An informative measurement may have zero *one-sample* decision value:
    # reference posterior 0.35 or 0.65 both below the action threshold 0.75.
    # Nuisance bit Z independent of H, perfect observation: I((H,Z);Z)=1 bit,
    # posterior on H and decision risk unchanged.
    result["policies"]=policies
    result["irrelevant_bit_example"]={"mutual_information_bits":1,"evsi":0}
    Path("decision_results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
