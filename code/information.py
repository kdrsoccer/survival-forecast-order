"""Exact sign checks for two signals of equal accuracy and mutual information."""
from fractions import Fraction as Q
from math import log
def masses(k):
    # Integer masses out of 300, entries ordered (hard,easy).
    return [(10+2*k,2*k),(90-2*k,200-2*k)]
def mutual(k):
    v=Q(1)
    for h,l in masses(k):
        v*=Q(3*h,h+l)**h*Q(3*l,2*(h+l))**l
    return v
def tilt(k,lo,hi):
    # Enclose the exponential of 300 F(s) where lo <= 4**s <= hi.
    a=b=Q(1)
    for h,l in masses(k):
        a*=((h*lo+l/hi)/(h+l))**(h+l)
        b*=((h*hi+l/lo)/(h+l))**(h+l)
    return a,b
lo,hi=Q(2094588,10**6),Q(2094589,10**6)
assert lo**15 < 4**8 < hi**15
assert mutual(15)<mutual(0)<mutual(16)
assert tilt(0,lo,hi)[0]>1
assert tilt(15,lo,hi)[1]<tilt(14,lo,hi)[0]<1
E=tilt(15,Q(2),Q(2))[1]
assert E<tilt(14,Q(2),Q(2))[0]
assert E**8*3**25<1
print('All strict sign comparisons passed with rational arithmetic.')
def entropy(x):
    return -sum(y*log(y) for y in (x,1-x) if y)
def M(f):
    return entropy((.1+4*f)/3)-(entropy(.1+2*f)+2*entropy(f))/3
a,b=.15,.16
for _ in range(60):
    x=(a+b)/2
    if M(x)<M(0):a=x
    else:b=x
print('Second false positive rate %.12f; hit rate %.12f; common MI %.12f nats'%(a,.1+2*a,M(0)))
for k in [0,14,15,16]:
    print('f=%.2f   MI %.8f   F(1/2) %.8f   F(8/15) [%.8f, %.8f]'%(k/100,
        log(mutual(k))/300,log(tilt(k,Q(2),Q(2))[1])/300,
        *(log(x)/300 for x in tilt(k,lo,hi))))
