"""A tiny retrieval diagnostic; not a persistent retrieval service."""
from collections import Counter
from pathlib import Path
from math import log, sqrt
import json, re, statistics, zipfile

ROOT=Path(__file__).parent
STOP=set("a an and are as at be but by can could did do does for from had has have how i in into is it its may of on or our should so than that the their them then they this to use was were what when where which who why will with would you your".split())
def tokens(s):
    return [t for t in re.findall(r"[a-z0-9]+",s.lower()) if t not in STOP]
def grams(s):
    val=" ".join(tokens(s))
    return Counter(val[i:i+3] for i in range(max(0,len(val)-2)))
def cosine(a,b):
    sa=sum(x*x for x in a.values());sb=sum(x*x for x in b.values())
    if not sa or not sb:return 0.0
    return sum(x*b.get(k,0) for k,x in a.items())/sqrt(sa*sb)
def ordered(scores):
    return sorted((k for k,v in scores.items() if v>0),key=lambda k:(-scores[k],k))
def bm25(query,docs):
    q=set(tokens(query));data={k:Counter(tokens(v)) for k,v in docs.items()}
    sizes={k:sum(v.values()) for k,v in data.items()};avg=statistics.mean(sizes.values())
    idf={t:log(1+(len(docs)-sum(t in v for v in data.values())+.5)/(sum(t in v for v in data.values())+.5)) for t in q}
    return {k:sum(idf[t]*(v[t]*2.2)/(v[t]+1.2*(.25+.75*sizes[k]/avg)) for t in sorted(q) if v[t]) for k,v in data.items()}
def fuse(*rankings):
    scores=Counter()
    for ranking in rankings:
        for r,k in enumerate(ranking,1):scores[k]+=1/(60+r)
    return ordered(scores)
def rank(query,docs):
    lex=ordered(bm25(query,docs))
    q=grams(query);header=ordered({k:cosine(q,grams(v[:320])) for k,v in docs.items()})
    return {"lexical":lex[:5],"fused":fuse(lex,header)[:5]}
def score_rank(relevant,ranked):
    rel=set(relevant)
    if not rel:raise ValueError("no-record query")
    hits=[i for i,k in enumerate(ranked,1) if k in rel]
    return dict(recall=len(set(ranked)&rel)/len(rel),rr=1/min(hits) if hits else 0,hit=int(bool(hits)))
def gate(query,ranked,docs):
    return bool(ranked and len(set(tokens(query))&set(tokens(docs[ranked[0]])))>=2)
def run():
    with zipfile.ZipFile(ROOT/"corpus_v02.zip") as z:
        docs={n:z.read(n).decode() for n in sorted(z.namelist())}
    qs=json.loads((ROOT/"queries.json").read_text())
    rows=[]
    for q in qs:
        relevant=q["relevant"]
        if not set(relevant)<=docs.keys():raise RuntimeError("missing qrel")
        for method,ranked in rank(q["query"],docs).items():
            accepted=gate(q["query"],ranked,docs)
            row=dict(id=q["id"],method=method,ranked=ranked,accepted=accepted,positive=bool(relevant))
            if relevant:
                row.update(score_rank(relevant,ranked))
                row["gated_recall"]=row["recall"] if accepted else 0.0
            rows.append(row)
    summary={}
    for m in ("lexical","fused"):
        pos=[r for r in rows if r["method"]==m and r["positive"]]
        neg=[r for r in rows if r["method"]==m and not r["positive"]]
        summary[m]={k:statistics.mean(r[k] for r in pos) for k in ("recall","rr","hit","gated_recall")}
        summary[m].update(false_returns=sum(bool(r["ranked"]) for r in neg),gated_false_returns=sum(r["accepted"] for r in neg),positives=len(pos),controls=len(neg))
    return dict(cards=len(docs),summary=summary,rows=rows)
if __name__=="__main__":
    result=run()
    (ROOT/"results.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
    print(json.dumps(dict(cards=result["cards"],summary=result["summary"]),indent=2,sort_keys=True))
