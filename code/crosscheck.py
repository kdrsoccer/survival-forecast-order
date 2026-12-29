"""Exact independent checks of the recorded output. Use with assertions enabled."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import re

def direct(n):
    # In the original walk, the denominator is the sum of prefix products.
    # Every common denominator scales by 4 at each stage.
    total = Fraction(0)
    for word in product((1,16),repeat=n-1):
        den = prefix = weight = 1
        for a in word:
            prefix *= a
            den = 4*den + prefix
            if a==1:
                weight *= 2
        total += Fraction(weight*4**(n-1), den)
    return total / 3**(n-1)

def pair(text):
    left, right, den = map(int, re.search(r'\[(\d+), (\d+)\] / (\d+)',text).groups())
    assert 0<=left<=right<=den
    return Fraction(left,den), Fraction(right,den)

if __name__=="__main__":
    if not __debug__:
        raise RuntimeError('Please enable assertions')
    here = Path(__file__).resolve().parent
    old = pair((here/'original.txt').read_text())
    *results,decimal = (here/'dual.txt').read_text().splitlines()
    intervals = {int(line.split(' ')[0][2:]):pair(line) for line in results}
    for n in (2,3,10):
        lower, upper = intervals[n]
        assert lower <= direct(n) <= upper
        print('Checked exact average over',2**(n-1),'environments at target',n)
    lo, hi = intervals[1000]
    assert old[0] < lo < hi < old[1]
    rounded_lo, rounded_hi = map(Fraction,re.findall(r'0\.\d+',decimal))
    assert rounded_lo <= lo <= hi <= rounded_hi
    assert (rounded_hi-rounded_lo)<Fraction(2,10**9)
    print('New exact endpoints and outward decimal bounds verified.')
    print('Ratio of previous to new rational width %.2f'%float((old[1]-old[0])/(hi-lo)))
