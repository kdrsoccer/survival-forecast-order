"""Exact optimization at consecutive targets. Run with Python 3, assertions enabled.
Each future signal through level N-1 is known at level 2 for N <= 7.
The maximization at every stage precedes observation of the next hidden state.
"""
from functools import lru_cache
from verify import Q, W, V, P, R, dec, weighted_cells, product, factorial
loss=Q(9,20)
capacities=[0,1,3,6,9,13,17]
for i,cap in enumerate(capacities[1:],1):
    if i>1: assert (1/loss)**(5*(cap-i)) < factorial(i)**7 < (1/loss)**(5*(cap-i+1))
def optimum(channel,N):
    assert 4<=N<=7
    cells=weighted_cells(channel)
    powers=[loss**m for m in range(capacities[N-1]+1)]
    @lru_cache(None)
    def value(i,x,spent,h,word):
        # x is x_{i-1}. All sums over the next state use joint weights.
        # Thus this continuation includes the probability of the unconsumed word.
        available=capacities[i]-spent
        assert len(word)==N-1-i and available>=1
        if not word:
            return 1/(1+R[h]*(1-(1-powers[available])*x))
        weights=cells[word[0]]
        best=Q(0)
        for m in range(1,available+1):
            y=1/(1+R[h]*(1-(1-powers[m])*x))
            candidate=y*sum(a*value(i+1,y,spent+m,k,word[1:])
                            for k,a in enumerate(weights) if a)
            best=max(candidate,best)
        return best
    total=Q(0)
    for h,j in product(range(2),repeat=2):
        x=1/(1+R[h])
        total+=P[h]*P[j]*x*sum(value(2,x,1,j,w) for w in
                                  product(range(len(cells)),repeat=N-3))
    value.cache_clear()
    return total
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Please enable assertions.')
    from certificate import certificate, precision, W as cw, V as cv
    for n in [4,5,6,7]:
        w,v=optimum(W,n),optimum(V,n)
        den=9*30**(n-3)
        for exact,integer_channel in ((w,cw),(v,cv)):
            bottom=Q(certificate(integer_channel,n),den*precision)
            assert bottom<=exact<bottom+Q(1,precision)
        assert (w-v)*(-1 if n==5 else 1)>Q(2,100000)
        print(n,dec(w),dec(v),dec(w-v),flush=True)
