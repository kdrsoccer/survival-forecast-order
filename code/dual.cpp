// Independent bound for the no-killing ceiling. See ceiling.md for the proof.
// GNU C++17 or Clang C++17 with unsigned __int128 support.
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
#include <algorithm>
using U = std::uint64_t;
using Big = unsigned __int128;
constexpr int bins = 6000, octaves = 76, last = bins * octaves;
constexpr U scale = 4*bins, weight = U(1)<<32, prob = U(1)<<44;
struct Value { U lower, upper; };
struct Map { int left; U p_weight, x_weight; };

// All grid coordinates multiplied by scale.
Big grid(int j) {
    return Big(4*(bins+j%bins)) << (j/bins);
}
// Locate y (also scaled) using a binary search.
// The out-of-range sentinel consists of two copies of the interval [0,1].
Map make_map(Big y) {
    if (y>grid(last)) return {last+1,0,0};
    int j=0, k=last;
    while (k>j+1) {
        int mid=(j+k)/2;
        if (grid(mid)<=y) j=mid;
        else k=mid;
    }
    Big a=grid(j), b=grid(k), span=b-a;
    assert(a<=y && y<=b && b%span==0);
    // Upper chord in x, lower chord in p=1/x. Round toward the
    // larger x for the lower bound and toward the smaller x for the upper.
    Big t=weight*(y-a);
    U upward=U((t*(b/span)+y-1)/y), downward=U(t/span);
    assert(downward<=upward && upward<=weight);
    return {j,upward,downward};
}
template<bool Lower> Big sample(const std::vector<Value>& vals, const Map& m) {
    auto a=vals[m.left], b=vals[m.left+1];
    if (Lower) return Big(weight-m.p_weight)*a.lower+Big(m.p_weight)*b.lower;
    return Big(weight-m.x_weight)*a.upper+Big(m.x_weight)*b.upper;
}
int main() {
    std::vector<Value> cur(last+3,{0,prob}), nxt=cur;
    std::vector<std::array<Map,2>> maps(last+1);
    for (int j=0; j<=last; ++j) {
        Big x=grid(j), num=Big(prob)*scale;
        cur[j]={U(num/x),U((num+x-1)/x)};
        maps[j]={make_map(scale+x/4),make_map(scale+4*x)};
    }
    for (int N=2; N<=1000; ++N) {
        for (int j=0; j<=last; ++j) {
            auto& a=maps[j][0]; auto& b=maps[j][1];
            Big l=2*sample<true>(cur,a)+sample<true>(cur,b);
            Big u=2*sample<false>(cur,a)+sample<false>(cur,b);
            nxt[j]={U(l/(3*weight)),U((u+3*weight-1)/(3*weight))};
            assert(nxt[j].lower<=nxt[j].upper && nxt[j].upper<=prob);
        }
        std::swap(cur,nxt);
        auto v=cur.front();
        if (N==2) assert(v.lower*5<=3*prob && 3*prob<=v.upper*5);
        if (N==3) assert(v.lower*567<=272*prob && 272*prob<=v.upper*567);
        if (N==2 || N==3 || N==10 || N==100 || N==1000)
            std::printf("C_%d in [%llu, %llu] / %llu\n",N,
             (unsigned long long)v.lower,(unsigned long long)v.upper,(unsigned long long)prob);
    }
    // Produce a second pair of rigorous outward-rounded decimal bounds.
    const U m=1000000000000ULL;
    std::printf("C_1000 in [0.%012llu, 0.%012llu]\n",
        (unsigned long long)(Big(cur[0].lower)*m/prob),
        (unsigned long long)((Big(cur[0].upper)*m+prob-1)/prob));
}
