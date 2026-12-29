# The ceiling at level 1,000

The supplied dual.cpp calculates a rigorous interval for the unconditional probability of reaching a given level in the absence of skill loss. The walk starts at level 1 and fails at level 0. The downward-to-upward odds are 1/4 and 4 with probabilities 2/3 and 1/3 at each new level. The expectation integrates over both the environment and the walk.

## Result

The exact integer enclosure at level 1,000 is

$$
\frac{5260620847171}{17592186044416}
\le C_{1000}\le
\frac{5260620882217}{17592186044416}.
$$

Rounding the lower endpoint down and the upper endpoint up gives
$[0.299031674283,0.299031676276]$.
This interval has width below $2\times10^{-9}$. The original curvature-based enclosure in `results/original.txt` contains the new interval. Its rational width was about 1,118 times larger. Both calculations put the ceiling below 30%.

## Proof of the two interpolation bounds

The no-killing hitting probability conditional on the odds is the reciprocal of one plus the sum of successive prefix products of the odds through level $N-1$. Independence and invariance under reversal of this finite sequence give $C_N=g_{N-1}(1)$ with

$$
g_0(x)=1/x,\qquad
g_{n+1}(x)=\frac{2g_n(1+x/4)+g_n(1+4x)}{3}.
$$

Every $g_n$ is an average of terms $1/(A+Bx)$ with $A\ge0$, $B>0$. Each is decreasing and convex on $x\ge1$. In the coordinate $p=1/x$ it becomes $p/(Ap+B)$, which is concave since its second derivative is $-2AB/(Ap+B)^3$. Both properties pass to averages.

Take grid nodes $a<b$ and evaluate at $a\le y\le b$. The chord in $x$ gives an upper bound, and the chord in $p$ gives a lower bound. Put

$$
t=\frac{y-a}{b-a},\qquad u=\frac{1/a-1/y}{1/a-1/b}=\frac{b(y-a)}{y(b-a)}.
$$

Since the exact function is decreasing, rounding $u$ upward and $t$ downward still gives valid bounds. Calling those rounded weights $u_+$ and $t_-$, and writing $L$ and $U$ for valid bounds at the nodes, we obtain

$$
(1-u_+)L(a)+u_+L(b)\le g_n(y)\le (1-t_-)U(a)+t_-U(b).
$$

The monotonicity argument is applied to the exact values before replacing them by their bounds. The stored arrays need no monotonicity assumption. All weights are nonnegative. Taking the two weighted averages in the recursion and rounding outward therefore proves the bounds inductively. The initialization encloses $1/x$ directly. Out-of-range arguments use $[0,1]$, valid for every $g_n$ at $x\ge1$. No bound on derivatives over a truncated tail is needed.

## Integer arithmetic

There are 6,000 equal cells in each dyadic interval from 1 to $2^{76}$. Multiplication by 24,000 makes all grid coordinates and both transition arguments integral. On every cell $b/(b-a)$ is an integer. Weights use multiples of $2^{-32}$ and stored probabilities use multiples of $2^{-44}$. The largest scaled grid coordinate is below $2^{91}$. Before division the weight numerators are bounded by $2^{32}y+y<2^{124}$ in scaled coordinates, since $(y-a)b/(b-a)\le y$. Transition numerators with rounding fit below $2^{79}$. The program uses unsigned 128-bit intermediates. The bounds concern the default constants in the source.

## Reproduction

Run `python3 reproduce.py` from the repository root with a C++17 compiler supporting unsigned 128-bit integers. The runner builds both solvers, compares the results with [dual.txt](../results/dual.txt) and [original.txt](../results/original.txt), and runs [crosscheck.py](crosscheck.py) on the fresh output.

The cross-check enumerates every environment at levels 2, 3 and 10 with exact fractions. It also checks inclusion in the wider interval and the direction of decimal rounding. At level 1,000 the interpolation inequalities and the integer recursion establish the bounds.
