"""Reproduce the four-level optimization and the analytic sign tests.
Only the Python standard library is needed. Assertions must be enabled.
"""
from fractions import Fraction as Q
from math import factorial, log, sqrt, pi
from decimal import Decimal, getcontext
from itertools import product
from pathlib import Path
from csv import writer
getcontext().prec = 28
def dec(x):
    return Decimal(x.numerator)/Decimal(x.denominator)
P=(Q(2,3),Q(1,3))
R=(Q(1,4),Q(4))
d=Q(99,100)
def from_counts(rows):
    return tuple(tuple(Q(n,10) for n in a) for a in rows)
W=from_counts([[4,6,0],[0,9,1]])
V=from_counts([[6,4],[1,9]])
C=from_counts([[10,0],[9,1]])

def weighted_cells(channel):
    assert all(sum(r)==1 for r in channel)
    return [(P[0]*a,P[1]*b) for a,b in zip(*channel)]

def crossing(i,j,k,m):
    # level 1 has one position; remaining 251 positions split at levels 2 and 3
    a,b=d**m,d**(251-m)
    return 1/(1+i+j*(i+a)*(1+k)+k*(1+i)*b)
def second_method(i,j,k,m):
    x=Q(0);p=Q(1)
    for r,n in zip((i,j,k),(1,m,251-m)):
        x=1/(1+r*(1-(1-d**n)*x))
        p*=x
    return p
def values(name,channel,out):
    value=Q(0)
    for x,y in product((0,1),repeat=2):
        i,j=R[x],R[y]
        table=[tuple(crossing(i,j,k,m) for k in R) for m in range(1,98)]
        for m,row in enumerate(table,1):
            assert row==tuple(second_method(i,j,k,m) for k in R)
        best=[]
        for col,(a,b) in enumerate(weighted_cells(channel),1):
            rank=sorted(((a*l+b*h,m) for m,(l,h) in enumerate(table,1)),reverse=True)
            gain,m=rank[0]
            assert gain>rank[1][0]
            value+=P[x]*P[y]*gain
            best.append(m)
            out.writerow([name,str(i),str(j),col,m,251-m,str(dec(gain/(a+b))),str(dec((gain-rank[1][0])/(a+b)))])
        print(name, str(i),str(j),best)
    return value

def exponential(channel,x,y):
    # Return bounds on exp(30 F(s)) whenever 0 < x <= 4**s <= y.
    low=high=Q(1)
    for a,b in weighted_cells(channel):
        power=(a+b)*30
        assert power.denominator==1
        low*=((a/y+b*x)/(a+b))**int(power)
        high*=((a/x+b*y)/(a+b))**int(power)
    return low,high

def F(channel,s):
    return sum(float(a+b)*log(float(a/(a+b))*4**(-s)+float(b/(a+b))*4**s)
               for a,b in weighted_cells(channel))

def profile(ch):
    lo,hi=.5,1.
    for _ in range(80):
        x=(hi+lo)/2
        if F(ch,x)>0:hi=x
        else:lo=x
    I=-F(ch,.5)
    return I,lo,max(1/lo,2*(1-6*I))

def fisher(ch,p):
    return sum((y-x)**2/((1-p)*x+p*y) for x,y in zip(*ch))

def finite_family():
    loss=Q(2,5)
    for i,n in [(1,0),(2,1),(3,2)]:
        assert (1/loss)**(5*n)<=factorial(i)**7<(1/loss)**(5*(n+1))
    for r,target in [(Q(1,5),Q(540,1897)),(Q(2,5),Q(1))]:
        diffs=[]
        for k in (r,1/r):
            def h(m):
                return 1/(1+r+r*(r+loss**m)*(1+k)+k*(1+r)*loss**(4-m))
            diffs.append(h(2)-h(1))
        assert diffs[0]/(diffs[0]-diffs[1])==target
    print('Four-level test family, capacities and both endpoints passed.')

def signs():
    # The cleared Fisher identity has degree at most five.
    for i in range(1,8):
        p=Q(i,8)
        assert (fisher(W,p)-fisher(V,p))*5*p*(1-p)*(p+2)*(6-5*p)*(5*p+4)==6*(5*p-2)**2
    # The critical exponent for W is 3/4. 4^(3/4) = 2 sqrt(2).
    # The third posterior is 1, the intermediate posterior is 3/7.
    assert -3*8+21+3==0
    assert Q(4,7)/4 + Q(3,7)*2 == 1
    ew=exponential(W,Q(2),Q(2))[0]
    assert ew==Q(8,7)**21/128 and 3**5*ew**3<1   # I_W > 1/18
    lo,hi=Q(26918,10000),Q(26919,10000)
    assert lo**7<4**5<hi**7
    for ch in [V,C]:
        assert exponential(ch,lo,hi)[0]>1
    for i,n in [(1,0),(2,96),(3,249)]:
        assert (1/d)**(5*n)<=factorial(i)**7<(1/d)**(5*(n+1))
    assert W[0][0]+W[0][1]==C[0][0] and W[1][0]+W[1][1]==C[1][0]
    print('All threshold, budget and Fisher signs passed.')
def main():
    if not __debug__: raise RuntimeError('Please enable assertions.')
    finite_family()
    signs()
    result={}
    with Path('allocations.csv').open('w',newline='') as stream:
        out=writer(stream)
        out.writerow(['channel','r1','r2','signal_column','m2','m3','probability','margin_over_second_best'])
        for name,ch in [('W',W),('V',V),('C',C)]:
            assert sum(max(a,b) for a,b in weighted_cells(ch))==Q(7,10)
            result[name]=values(name,ch,out)
            print(name, 'V4',dec(result[name]),'I s0 critical',*[f'{v:.10f}' for v in profile(ch)])
    gap=result['V']-result['W']
    assert Q(811,10**7)<gap<Q(813,10**7)
    assert Q(31365317,10**8)<result['W']<Q(31365318,10**8)
    assert Q(31373437,10**8)<result['V']<Q(31373438,10**8)
    print('V minus W, exact fraction displayed in decimal',dec(gap))
    print('Finite and limiting signs are opposite.')
    alerts=Q(19,30)
    I=-(float(alerts)*log(49/38)-float(1-alerts)*log(2))
    sd=sqrt(float(alerts*(1-alerts)))*log(49/19)
    assert 169**19<4**11*76**19
    ell=.5/I
    print('Sensitive example, crossover and square-root constant:',ell,2*sd*sqrt(ell/(2*pi)))
if __name__=='__main__':main()
