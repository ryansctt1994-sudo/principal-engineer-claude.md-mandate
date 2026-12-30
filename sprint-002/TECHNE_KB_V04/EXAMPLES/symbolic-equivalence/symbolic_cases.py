"""Self-contained symbolic/numeric knowledge examples; requires existing SymPy."""
from decimal import Decimal,localcontext
from fractions import Fraction
from math import sqrt
import random,json,sympy as sp

def algebra():
    x=sp.Symbol("x",real=True)
    r=(x*x-1)/(x-1)
    reduced=sp.cancel(r)
    rng=random.Random(3690);checks=0
    while checks<64:
        a=rng.randint(-100,100)
        if a==1:continue
        if Fraction(a*a-1,a-1)!=a+1:raise RuntimeError("rational identity mismatch")
        checks+=1
    pos=sp.Symbol("u",nonnegative=True)
    conjugate=sp.expand((sp.sqrt(pos+1)-sp.sqrt(pos))*(sp.sqrt(pos+1)+sp.sqrt(pos)))-1
    return dict(cancelled=str(reduced),original_at_one=str(r.subs(x,1)),
                reduced_at_one=str(reduced.subs(x,1)),fraction_checks=checks,
                root_real=str(sp.sqrt(x*x)),root_at_minus_two=str(sp.sqrt(x*x).subs(x,-2)),
                conjugate_identity=bool(sp.simplify(conjugate)==0))
def numerical():
    rows=[]
    for x in (0.,1.,100.,1e4,1e8,1e12,1e16,1e20,1e30):
        direct=sqrt(x+1)-sqrt(x)
        stable=1/(sqrt(x+1)+sqrt(x))
        with localcontext() as c:
            c.prec=110
            dx=Decimal.from_float(x)
            reference=(dx+1).sqrt()-dx.sqrt()
            a=abs(Decimal.from_float(direct)-reference)/reference
            b=abs(Decimal.from_float(stable)-reference)/reference
            rows.append(dict(x=x,direct=direct,stable=stable,reference=str(+reference),
                             direct_relative_error=float(a),stable_relative_error=float(b)))
    return rows
def conjecture():
    n=sp.Symbol("n")
    def summation(k):return sum(i**3 for i in range(1,k+1))
    polynomial=sp.interpolate([(k,summation(k)) for k in range(5)],n)
    holdout=sum(polynomial.subs(n,k)==summation(k) for k in range(5,21))
    base=bool(polynomial.subs(n,0)==0)
    residual=sp.Poly(sp.expand(polynomial-polynomial.subs(n,n-1)-n**3),n)
    return dict(candidate=str(sp.factor(polynomial)),fit_points=5,heldout_matches=holdout,heldout_points=16,
                base=base,zero_difference_polynomial=bool(residual.is_zero))
def result():
    return dict(sympy=sp.__version__,algebra=algebra(),numerical=numerical(),conjecture=conjecture())
if __name__=="__main__":
    print(json.dumps(result(),sort_keys=True,indent=2))
