// Standalone verifier. It consumes exported tables, never executes their generator.
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <tuple>
#include <vector>

using Z=int64_t;
using I=std::pair<Z,Z>;
using W=__int128;
struct Table {int bits; std::vector<I> rows;};
std::map<std::tuple<char,int,int>,Table> tables;
uint64_t tests=0, images=0, rows=0;

[[noreturn]] void error(const char* text) {
    std::cerr<<text<<"\n"; std::exit(1);
}

// Check q(c+every source interval) as a real closed interval in one
// destination interval, using only exact comparisons after clearing powers.
void included(const Table& src,const Table& dst,int c,int a,int b) {
    ++tests;
    size_t pos=0;
    const W den=W(b)<<src.bits;
    const W mul=W(a)<<dst.bits;
    const W shift=W(c)*(W(1)<<src.bits);
    for(const auto& range:src.rows) {
        ++images;
        const W low=mul*(range.first+shift), high=mul*(range.second+shift);
        while(pos<dst.rows.size() && W(dst.rows[pos].second)*den<low) ++pos;
        if(pos==dst.rows.size() || W(dst.rows[pos].first)*den>low ||
                W(dst.rows[pos].second)*den<high) error("closure inclusion failed");
    }
}

int main(int argc,char** argv) {
    if(argc>2) error("expected at most one binary output path");
    std::ios::sync_with_stdio(false); std::cin.tie(nullptr);
    char family; int p,n,bits; size_t count;
    while(std::cin>>family>>p>>n>>bits>>count) {
        const bool coarse=family=='C';
        if(!coarse && family!='F') error("unknown family");
        const int max_mass=coarse?6:3;
        const int actual_bits=coarse?20:(p+n<=1?40:p+n==2?35:27);
        if(p<0 || n<0 || p+n>max_mass || bits!=actual_bits || !count) error("bad header");
        const auto key=std::make_tuple(family,p,n);
        if(tables.count(key)) error("duplicate table");
        auto& t=tables[key]; t.bits=bits; t.rows.reserve(count);
        bool zero=false;
        for(size_t i=0;i<count;++i) {
            Z lo,hi;
            if(!(std::cin>>lo>>hi) || lo>hi || (i && t.rows.back().second>=lo))
                error("invalid interval sequence");
            if(lo<=0 && hi>=0) zero=true;
            t.rows.emplace_back(lo,hi);
        }
        if(!zero) error("zero missing");
        rows+=count;
        for(int c=-n;c<=p;++c) {
            auto child=std::make_tuple(family,p-std::max(c,0),n-std::max(-c,0));
            if(!tables.count(child)) error("missing lower budget");
            included(tables.at(child),t,c,64,81);
            included(tables.at(child),t,c,128,243);
        }
    }
    if(!std::cin.eof() || tables.size()!=38) error("incomplete stream");
    if(argc==2) {
        uint16_t endian=1;
        if(*reinterpret_cast<unsigned char*>(&endian)!=1) error("binary writer requires little endian");
        std::ofstream file(argv[1],std::ios::binary);
        auto put=[&](int64_t x){file.write(reinterpret_cast<const char*>(&x),sizeof(x));};
        put(38);
        for(const auto& entry:tables) {
            const auto& [f,p,n]=entry.first;
            const auto& t=entry.second;
            put(f);put(p);put(n);put(t.bits);put(t.rows.size());
            for(const auto& [lo,hi]:t.rows) {put(lo);put(hi);}
        }
        file.close();
        if(!file) error("could not save validated tables");
    }
    std::cout<<"tables="<<tables.size()<<" intervals="<<rows<<" inclusions="<<tests
             <<" interval_images="<<images<<" verified\n";
}
