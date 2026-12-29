"""Integer certificates for the changes of ranking.
Evaluate the whole path before maximizing, independently of switches.py.
"""
from functools import lru_cache
from itertools import product
caps=(0,1,3,6,9,13,17)
precision=10**10
W=((8,0),(12,9),(0,1)) # integer joint masses, per signal, out of 30
V=((12,1),(8,9))
@lru_cache(None)
def terminal(states,choices):
    # u1=1. At each step both u_i and u_{i-1} have the common denominator den.
    prev,u,den=0,1,1
    for h,m in zip(states,choices):
        a,b=((1,4),(4,1))[h]
        scale=20**m
        den*=b*scale
        prev,u=u*b*scale, b*scale*u+a*(scale*(u-prev)+9**m*prev)
    return precision*den//u
def certificate(ch,n):
    @lru_cache(None)
    def visit(states,rosters,word):
        i=len(states)
        cap=caps[i]-sum(rosters)
        if not word:
            return terminal(states,rosters+(cap,))
        weights=ch[word[0]]
        return max(sum(weight*visit(states+(h,),rosters+(m,),word[1:])
                       for h,weight in enumerate(weights) if weight)
                   for m in range(1,cap+1))
    result=sum((2-h)*(2-j)*visit((h,j),(1,),word)
               for h,j in product((0,1),repeat=2)
               for word in product(range(len(ch)),repeat=n-3))
    visit.cache_clear()
    return result
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Please enable assertions.')
    for n in [4,5,6,7]:
        w,v=(certificate(ch,n) for ch in (W,V))
        den=9*30**(n-3)
        print(n,w,v,den,flush=True)
        assert (w-v)*(-1 if n==5 else 1)>den
        terminal.cache_clear()
