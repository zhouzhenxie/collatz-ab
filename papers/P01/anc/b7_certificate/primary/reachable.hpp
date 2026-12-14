// Rigorous grid enclosure of the normalized contributions of earlier support.
#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <utility>
#include <vector>

namespace reachable {
constexpr int max_order=8;
constexpr int unit=1<<20;
constexpr int mass_limit=6;
using Interval=std::pair<int,int>;
using Union=std::vector<Interval>;
struct Cover { Union intervals; std::vector<uint64_t> bits; int first,last; };
inline Cover all[max_order+1][max_order+1];

inline int floor_div(int64_t a,int b) {
    return a>=0?a/b:-((-a+b-1)/b);
}
inline int ceil_div(int64_t a,int b) {return -floor_div(-a,b);}
inline Union merge(Union intervals) {
    std::sort(intervals.begin(),intervals.end());
    Union result;
    for (auto [lo,hi]:intervals) {
        if(result.empty() || lo>result.back().second+1) result.emplace_back(lo,hi);
        else result.back().second=std::max(result.back().second,hi);
    }
    return result;
}
inline void append(Union& into, const Union& from, int c,int d,int p) {
    for(auto [lo,hi]:from) {
        int x=floor_div(int64_t(d)*(lo+c*unit),p);
        int y=ceil_div(int64_t(d)*(hi+c*unit),p);
        into.emplace_back(x,y);
    }
}
inline void make(int order) {
    for(int total=0;total<=mass_limit;++total) {
        for(int pos=0;pos<=std::min(total,order);++pos) {
            int neg=total-pos;
            if(neg>order) continue;
            auto& dest=all[pos][neg];
            Union base={{0,0}};
            for(int c=-neg;c<=pos;++c) {
                if(!c) continue;
                auto& child=all[pos-std::max(0,c)][neg-std::max(0,-c)];
                append(base, child.intervals, c,64,81);
                append(base, child.intervals, c,128,243);
            }
            Union cover=merge(std::move(base));
            while(true) {
                Union next=cover;
                append(next,cover,0,64,81);
                append(next,cover,0,128,243);
                next=merge(std::move(next));
                if(next==cover) break;
                cover=std::move(next);
            }
            dest.intervals=cover;
            dest.first=cover.front().first-3;
            dest.last=cover.back().second+3;
            dest.bits.resize((dest.last-dest.first+64)/64);
            for(auto [lo,hi]:cover) {
                for(int v=lo-3;v<=hi+3;++v) {
                    unsigned id=v-dest.first;
                    dest.bits[id/64]|=uint64_t(1)<<(id%64);
                }
            }
        }
    }
}
inline bool possible(int pos,int neg,double ylo,double yhi) {
    if(pos+neg>mass_limit) return true;
    const auto& c=all[pos][neg];
    int low=static_cast<int>(std::floor(-yhi*unit));
    int high=static_cast<int>(std::floor(-ylo*unit));
    low=std::max(low,c.first); high=std::min(high,c.last);
    if(low>high) return false;
    if(high-low<=4) {
        for(int v=low;v<=high;++v) {
            unsigned id=v-c.first;
            if(c.bits[id/64] & (uint64_t(1)<<(id%64))) return true;
        }
        return false;
    }
    auto it=std::lower_bound(c.intervals.begin(),c.intervals.end(),low-3,
          [](const Interval& i,int key){return i.second<key;});
    return it!=c.intervals.end() && it->first<=high+3;
}
}
