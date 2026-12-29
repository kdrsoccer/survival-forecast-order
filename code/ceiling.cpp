// Deterministic all-integer enclosures of the no-skill-loss hitting probability.
// g++ -O3 -std=c++17 ceiling.cpp -o ceiling && ./ceiling
// Requires a compiler supporting unsigned __int128, e.g. GCC or Clang.
#include <cstdint>
#include <cstdio>
#include <vector>
#include <utility>
#include <cassert>
using U = std::uint64_t;
using Wide = unsigned __int128;
constexpr int J = 4096, K = 72, LAST=K*J, STEPS=999;
constexpr U D=4*J, P=U(1)<<37, W=U(1)<<24;
// Every operation on a probability numerator fits in 64 bits: 3*P*W=3*2^61.
// The grid x in [1,2^K] uses exact integer x*D. Each octave has J equal bins.
Wide node(int i){return Wide(4*(J+i%J))<<(i/J);}
struct Index {int j; U f;};
Index locate(Wide y){
    if(y>node(LAST)) return {LAST+1,0};
    int k=0;
    while(y >= (Wide(D)<<(k+1))) k++;
    int j=k*J+int(y>>(k+2))-J;
    Wide rem=y-node(j);
    return {j, U((W*rem)>>(k+2))};
}
struct Bound {U lo,hi;};
Bound lerp(const std::vector<Bound>& v,Index z){
    if(z.j>LAST) return {0,P*W};
    if(z.j==LAST) return {v[LAST].lo*W,v[LAST].hi*W};
    Bound a=v[z.j],b=v[z.j+1];
    // The true weight on b lies in [z.f/W,(z.f+1)/W].
    // Choose whichever endpoint minimizes the lower or maximizes the upper.
    U l=z.f+(b.lo<a.lo), h=z.f+(b.hi>a.hi);
    return {a.lo*(W-l)+b.lo*l,a.hi*(W-h)+b.hi*h};
}
int main(){
    std::vector<Bound> v(LAST+1),next(LAST+1);
    std::vector<std::pair<Index,Index>> nbr(LAST+1);
    for(int i=0;i<=LAST;i++){
        Wide x=node(i);
        // f_0(x) = 1/x. Ratios here and below use integer outward rounding.
        v[i]={U((P*D)/x),U((P*D+x-1)/x)};
        nbr[i]={locate(D+x/4),locate(D+4*x)};
    }
    for(int n=1;n<=STEPS;n++){
        for(int i=0;i<=LAST;i++){
            auto [a,b]=nbr[i];
            auto s=lerp(v,a),t=lerp(v,b);
            next[i]={(2*s.lo+t.lo)/(3*W),(2*s.hi+t.hi+3*W-1)/(3*W)};
        }
        std::swap(v,next);
    }
    // f_n(x)=E[1/(A+B*x)] with A>=1 for n>=1. Convexity gives
    // nonnegative chord error. x^2 f_n'' <= 8/27 for n>=1 and <=2 for n=0.
    // On a bin of relative width <=1/J the accumulated interpolation error is
    // at most (1/4 + (STEPS-1)/27)/J^2. Subtract this from lower only.
    U den=U(108)*J*J;
    U err=(P*(27+4*(STEPS-1))+den-1)/den;
    assert(v[0].lo>=err);
    printf("Enclosure [%llu, %llu] / %llu\n",(unsigned long long)(v[0].lo-err),
        (unsigned long long)v[0].hi,(unsigned long long)P);
    printf("Approximate endpoints %.12f, %.12f\n",double(v[0].lo-err)/P,double(v[0].hi)/P);
}
