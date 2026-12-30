"""Bounded teaching example: maximize total weight of nonoverlapping half-open jobs."""
from bisect import bisect_right
from itertools import combinations, combinations_with_replacement

def validated(jobs):
    jobs=list(jobs)
    for job in jobs:
        if len(job)!=3 or any(type(x) is not int for x in job):
            raise ValueError("integer triples required")
        start,end,_=job
        if start>=end:
            raise ValueError("jobs must have positive duration")
    return jobs

def best_weight(jobs):
    jobs=sorted(validated(jobs),key=lambda x:x[1])
    ends=[e for _,e,_ in jobs]
    d=[0]
    for j,(start,end,w) in enumerate(jobs):
        # All preceding jobs ending at or before start form a prefix.
        p=bisect_right(ends,start,0,j)
        d.append(max(d[-1],w+d[p]))
    return d[-1]

def exhaustive(jobs):
    jobs=validated(jobs)
    best=0
    for k in range(1,len(jobs)+1):
        for subset in combinations(jobs,k):
            if all(e1<=s2 or e2<=s1 for (s1,e1,_),(s2,e2,_) in combinations(subset,2)):
                best=max(best,sum(w for _,_,w in subset))
    return best

def earliest_finish_heuristic(jobs):
    total=0
    end=None
    for s,e,w in sorted(validated(jobs),key=lambda x:x[1]):
        if w>0 and (end is None or s>=end):
            total+=w;end=e
    return total

def main():
    catalogue=((0,1,2),(1,2,2),(0,2,5),(2,4,4),(0,4,12),
               (1,3,3),(-1,0,1),(3,4,-1),(0,1,0))
    count=greedy_mismatch=0
    for size in range(6):
        for jobs in combinations_with_replacement(catalogue,size):
            exact=exhaustive(jobs)
            if best_weight(jobs)!=exact or best_weight(reversed(jobs))!=exact:
                raise RuntimeError(f"DP mismatch: {jobs}")
            greedy_mismatch+=earliest_finish_heuristic(jobs)!=exact
            count+=1
    example=[(0,2,1),(2,4,1),(0,4,5)]
    print(f"cases={count}; DP matches exact oracle={count}; reversed={count}")
    print(f"earliest-finish mismatches={greedy_mismatch}; explicit counterexample={example}: greedy={earliest_finish_heuristic(example)}, DP={best_weight(example)}")

if __name__=="__main__":main()
