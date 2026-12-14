#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <utility>
#include <vector>

namespace fine_reachable {
using I=std::pair<int64_t,int64_t>;
using U=std::vector<I>;
constexpr int fine_limit=3;
constexpr int index_bits=16;
struct Cover {
   int bits=0;
   U parts;
   int first=0;
   std::vector<int> index;
};
inline Cover cs[fine_limit+1][fine_limit+1];
inline int64_t fl(int64_t x,int64_t d) {return x>=0?x/d:-((-x+d-1)/d);}
inline int64_t ce(int64_t x,int64_t d) {return -fl(-x,d);}
inline U merge(U v) {
    // inputs in these lists come from at most three sorted streams in practice
    std::sort(v.begin(),v.end());
    U w;
    for(const auto& b:v) {
        if(w.empty() || b.first>w.back().second+1) w.push_back(b);
        else w.back().second=std::max(w.back().second,b.second);
    }
    return w;
}
inline void image(U& dst, const U& src, int c, int src_bits, int dest_bits,int d,int p) {
    assert(src_bits>=dest_bits);
    int64_t den=int64_t(p)<<(src_bits-dest_bits);
    for(auto [x,y]:src) {
        auto shift=int64_t(c)*(int64_t(1)<<src_bits);
        dst.emplace_back(fl(d*(x+shift),den),ce(d*(y+shift),den));
    }
}
inline void make() {
    for(int r=0;r<=fine_limit;++r) for(int p=0;p<=r;++p) {
        int n=r-p;
        auto& dest=cs[p][n];
        int bits=dest.bits=(r<=1?40:r==2?35:27);
        U base={{0,0}};
        for(int c=-n;c<=p;++c) {
            if(!c) continue;
            const auto& child=cs[p-std::max(0,c)][n-std::max(0,-c)];
            image(base,child.parts,c,child.bits,bits,64,81);
            image(base,child.parts,c,child.bits,bits,128,243);
        }
        U v=merge(std::move(base));
        while(true) {
            U nv=v;
            image(nv,v,0,bits,bits,64,81);
            image(nv,v,0,bits,bits,128,243);
            nv=merge(std::move(nv));
            if(nv==v) break;
            v=std::move(nv);
        }
        dest.parts=std::move(v);
        int K=bits-index_bits;
        dest.first=fl(dest.parts.front().first, int64_t(1)<<K)-1;
        int last=fl(dest.parts.back().second,int64_t(1)<<K)+1;
        size_t ix=0;
        for(int j=dest.first;j<=last;++j) {
            int64_t start=int64_t(j)*(int64_t(1)<<K);
            while(ix<dest.parts.size() && dest.parts[ix].second<start) ++ix;
            dest.index.push_back(ix);
        }
    }
}
inline bool possible(int p,int n,double lo,double hi) {
    if(p+n>fine_limit) return true;
    const auto& t=cs[p][n];
    double unit=std::ldexp(1.,t.bits);
    int64_t lower=int64_t(std::floor(-hi*unit))-2;
    int64_t upper=int64_t(std::ceil(-lo*unit))+2;
    int K=t.bits-index_bits;
    int i=fl(lower,int64_t(1)<<K)-t.first;
    int j=fl(upper,int64_t(1)<<K)-t.first;
    if(j<0 || i>=int(t.index.size())) return false;
    int start=t.index[std::max(i,0)], finish=j+1>=int(t.index.size())?int(t.parts.size()):t.index[j+1]+1;
    finish=std::min(finish,int(t.parts.size()));
    auto it=std::lower_bound(t.parts.begin()+start,t.parts.begin()+finish,lower,
                [](const I& v,int64_t x){return v.second<x;});
    return it!=t.parts.begin()+finish && it->first<=upper;
}
}
