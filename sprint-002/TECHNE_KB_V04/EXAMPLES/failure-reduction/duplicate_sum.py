"""Tutorial example: minimize a reproducible failure of a pure positive-integer function."""
def broken_total(xs):
    # Bug: unintentionally discards repeated values.
    return sum(set(xs))

def same_failure(xs):
    # Contract: positive integers, total includes multiplicity.
    return all(type(x) is int and x>0 for x in xs) and broken_total(xs)<sum(xs)

def reduce_failure(xs):
    """Try contiguous complement deletions; then prove one-deletion minimality.
    Specific, deterministic example, not a general failure diagnosis framework.
    """
    xs=list(xs)
    checks=0
    def check(seq):
        nonlocal checks
        checks+=1
        return same_failure(seq)
    if not check(xs):
        raise ValueError("requires the original undercount")
    granularity=2
    while len(xs)>0:
        chunk=(len(xs)+granularity-1)//granularity
        found=False
        for i in range(0,len(xs),chunk):
            candidate=xs[:i]+xs[i+chunk:]
            if check(candidate):
                xs=candidate
                granularity=max(2,granularity-1)
                found=True
                break
        if found:continue
        if granularity>=len(xs):break
        granularity=min(len(xs),granularity*2)
    if not check(xs) or any(check(xs[:i]+xs[i+1:]) for i in range(len(xs))):
        raise RuntimeError("not one-deletion minimal")
    return xs,checks

if __name__=="__main__":
    xs=[4,1,4,2,7,7,3]
    small,checks=reduce_failure(xs)
    print(f"original={xs}; reduced={small}; predicate checks={checks}")
    print(f"observed={broken_total(small)}; expected={sum(small)}")
