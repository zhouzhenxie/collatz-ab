// Query an independently validated finite union using only integer arithmetic.
#pragma once
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <stdexcept>
#include <utility>
#include <vector>

namespace checked_cover {
using Int=int64_t;
using Range=std::pair<Int,Int>;

inline Int floor_pow(Int x,int shift) {
    if(shift<0) throw std::runtime_error("unsupported grid scale");
    if(shift>=62) return x<0 ? -1 : 0;
    if(x>=0) return x>>shift;
    return -(((-x)+((Int(1)<<shift)-1))>>shift);
}

struct Cover {
    int bits=0;
    std::vector<Range> ranges;
    std::vector<uint64_t> mask;
    std::vector<uint32_t> jumps;
    Int origin=0;
    static constexpr int bucket_bits=16;

    void prepare(bool coarse) {
        if(coarse) {
            origin=ranges.front().first;
            mask.assign((ranges.back().second-origin)/64+1,0);
            for(auto [a,b]:ranges) {
                a-=origin;b-=origin;
                const auto fill=[&](Int start,Int end) {
                    int n=int(end-start+1);
                    mask[size_t(start/64)] |= (n==64?~uint64_t(0):((uint64_t(1)<<n)-1))<<(start%64);
                };
                while(a<=b) {
                    const Int end=std::min(b,(a/64)*64+63);
                    fill(a,end);a=end+1;
                }
            }
        } else {
            const int shift=bits-bucket_bits;
            origin=floor_pow(ranges.front().first,shift);
            const Int last=floor_pow(ranges.back().second,shift);
            size_t ix=0;
            for(Int j=origin;j<=last+1;++j) {
                const Int edge=j*(Int(1)<<shift);
                while(ix<ranges.size() && ranges[ix].second<edge) ++ix;
                jumps.push_back(uint32_t(ix));
            }
        }
    }

    bool intersects(Int low,Int high) const {
        low=std::max(low,ranges.front().first);
        high=std::min(high,ranges.back().second);
        if(low>high) return false;
        if(!mask.empty() && high-low<64) {
            const auto a=low-origin,b=high-origin;
            if(a/64==b/64) {
                const uint64_t left=~uint64_t(0)<<(a%64);
                const uint64_t right=~uint64_t(0)>>(63-(b%64));
                return (mask[a/64]&left&right)!=0;
            }
            return (mask[a/64]>>(a%64))!=0 ||
                    (mask[b/64]&(~uint64_t(0)>>(63-(b%64))))!=0;
        }
        size_t first=0,after=ranges.size();
        if(!jumps.empty()) {
            const Int j=floor_pow(low,bits-bucket_bits)-origin;
            first=jumps[size_t(j)];
            after=std::min(after,size_t(jumps[size_t(j+1)])+1);
        }
        const auto end=ranges.begin()+after;
        auto pos=std::lower_bound(ranges.begin()+first,end,low,
                    [](const Range& r,Int x){return r.second<x;});
        return pos!=end && pos->first<=high;
    }

    bool possible(int state_bits,Int state_low,Int state_high) const {
        int shift=state_bits-bits;
        // eps<2^-89, strictly less than one unit of any cover grid.
        const Int low=floor_pow(-state_high,shift)-1;
        const Int high=-floor_pow(state_low,shift)+1;
        return intersects(low,high);
    }
};
inline Cover coarse[7][7], fine[4][4];

inline void load(const char* name) {
    std::ifstream in(name,std::ios::binary);
    uint16_t endian=1;
    if(*reinterpret_cast<unsigned char*>(&endian)!=1) throw std::runtime_error("little-endian reader required");
    auto get=[&](){Int x; if(!in.read(reinterpret_cast<char*>(&x),sizeof(x))) throw std::runtime_error("corrupt grid"); return x;};
    if(get()!=38) throw std::runtime_error("wrong table count");
    for(int i=0;i<38;++i) {
        auto f=get(),p=get(),n=get(),bits=get(),count=get();
        bool c=f=='C';
        if((!c && f!='F') || p<0 || n<0 || p+n>(c?6:3) || count<1 ||
                bits!=(c?20:(p+n<2?40:(p+n==2?35:27)))) throw std::runtime_error("bad grid parameters");
        Cover& table=c?coarse[p][n]:fine[p][n];
        if(table.bits) throw std::runtime_error("repeated table");
        table.bits=int(bits);
        table.ranges.reserve(size_t(count));
        for(Int k=0;k<count;++k) {const Int l=get();const Int h=get();table.ranges.emplace_back(l,h);}
        table.prepare(c);
    }
    char extra;
    if(in.get(extra)) throw std::runtime_error("unexpected trailing grid data");
}

inline bool possible(int p,int n,int bits,Int low,Int high) {
    if(p+n<=6 && !coarse[p][n].possible(bits,low,high)) return false;
    return p+n>3 || fine[p][n].possible(bits,low,high);
}
} // namespace checked_cover
