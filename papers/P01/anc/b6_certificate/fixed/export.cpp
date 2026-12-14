#include "../reachable.hpp"
#include "../fine_reachable.hpp"
#include <cstdio>
#include <cstring>
#include <stdexcept>

template<class R> void show(char family, int p, int n, int scale, const R& ranges, bool full) {
    std::printf("%c %d %d %d %zu\n",family,p,n,scale,ranges.size());
    if(full) for(const auto& [lo,hi]:ranges)
        std::printf("%lld %lld\n",(long long)lo,(long long)hi);
}

void bit_coverage(const reachable::Cover& c) {
    for(auto [left,right]:c.intervals) {
        int lo=left-3-c.first, hi=right+3-c.first;
        if(lo<0 || hi<lo || hi>=int(c.bits.size()*64)) throw std::runtime_error("bitmap extent");
        while(lo<=hi) {
            int shift=lo%64, count=std::min(64-shift,hi-lo+1);
            uint64_t mask=(count==64?~uint64_t(0):((uint64_t(1)<<count)-1))<<shift;
            if((c.bits[lo/64]&mask)!=mask) throw std::runtime_error("bitmap false negative");
            lo+=count;
        }
    }
}

void index_coverage(const fine_reachable::Cover& c) {
    const int64_t width=int64_t(1)<<(c.bits-fine_reachable::index_bits);
    size_t pos=0;
    for(size_t j=0;j<c.index.size();++j) {
        int64_t floor=(int64_t(j)+c.first)*width;
        while(pos<c.parts.size() && c.parts[pos].second<floor) ++pos;
        if(size_t(c.index[j])!=pos) throw std::runtime_error("wrong fine index");
    }
    if(int64_t(c.first)*width>c.parts.front().first ||
       (int64_t(c.first)+int64_t(c.index.size()))*width<=c.parts.back().second)
        throw std::runtime_error("fine index extent");
}

int main(int argc, char** argv) {
    const bool full=argc==2 && std::strcmp(argv[1],"--export")==0;
    reachable::make(6);
    fine_reachable::make();
    for(int total=0;total<=6;++total) for(int p=0;p<=total;++p) {
        int n=total-p;
        auto& coarse=reachable::all[p][n];
        bit_coverage(coarse);
        show('C',p,n,20,coarse.intervals,full);
        if(total<=3) {
            auto& fine=fine_reachable::cs[p][n];
            index_coverage(fine);
            show('F',p,n,fine.bits,fine.parts,full);
        }
    }
}
