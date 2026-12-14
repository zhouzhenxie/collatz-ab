#include <Python.h>
#include "checked_cover.hpp"
#include <cmath>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <vector>

using Wide = __uint128_t;
using Signed = int64_t;
using Word = uint64_t;
constexpr int fixed_bits = 48;
constexpr Signed unit = Signed(1) << fixed_bits;
constexpr int cap = 512;
struct Gap { int power; Word low, high; int length, b; };
struct State { int bits; Signed low, high; };
struct Choice { int length, b, coefficient; };
std::vector<Gap> gaps;
Gap omitted;
std::array<Choice,14> choices;
uint64_t visited, refined, terminal_tests, hits, audits;
int last;
int shard=0, shards=1, root_edges=0;
PyObject* refine_fn;
PyObject* audit_fn;

[[noreturn]] void fail(const char* text) {
    std::fprintf(stderr, "%s\n",text);
    if(PyErr_Occurred()) PyErr_Print();
    std::abort();
}

Gap read_gap(PyObject* row) {
    Gap g;
    unsigned long long lo, hi;
    if(!PyArg_ParseTuple(row,"iKKii",&g.power,&lo,&hi,&g.length,&g.b)) fail("invalid gap");
    g.low=lo; g.high=hi;
    return g;
}

// Compare a positive product times 2^(-shift) against a positive integer.
int compare(Wide product, int shift, Word bound) {
    if(!bound || !product) fail("nonpositive comparison");
    Wide rhs = bound;
    if(shift >= 0) {
        if(shift >= 128 || rhs > (~Wide(0) >> shift)) return -1;
        rhs <<= shift;
    } else {
        if(product > rhs || shift <= -63) return 1;
        product <<= -shift; // product <= bound < 2^53 before shifting
    }
    return (product > rhs) - (product < rhs);
}

Word round_product(Wide product, int shift, bool ceiling) {
    if(shift >= 128) return ceiling ? 1 : 0;
    Wide result;
    if(shift > 0) {
        result = product >> shift;
        if(ceiling && (result << shift) != product) ++result;
    } else {
        if(shift <= -63 || product > (Wide(16*unit) >> -shift)) fail("unexpected product range");
        result = product << -shift;
    }
    if(result > Wide(16*unit)) fail("fixed interval too large");
    return static_cast<Word>(result);
}

PyObject* encoded_path(int depth) {
    PyObject* path=PyList_New(depth);
    for(int j=0;j<depth;++j) {
        const Choice c=choices[j];
        PyList_SET_ITEM(path,j,Py_BuildValue("(iii)",c.length,c.b,c.coefficient));
    }
    return path;
}

PyObject* exact_call(int depth, bool terminal) {
    PyObject* path=encoded_path(depth);
    PyObject* result=PyObject_CallFunction(refine_fn,"iOi",last,path,int(terminal));
    Py_DECREF(path);
    if(!result) fail("exact arithmetic failed");
    return result;
}

State exact_state(int depth) {
    ++refined;
    PyObject* result=exact_call(depth,false);
    State s;
    long long lo, hi;
    if(!PyArg_ParseTuple(result,"iLL",&s.bits,&lo,&hi)) fail("invalid exact interval");
    s.low=lo; s.high=hi;
    Py_DECREF(result);
    return s;
}

// A remaining positive/negative mass m preceding this position can
// contribute at most m*64/81 in its local slope coordinate.
Signed room(int mass) {
    return (64*mass*unit+80)/81 + 1; // the extra fixed ulp exceeds 28/m_17
}

void walk(int depth, int positive, int negative, int span, State s) {
    ++visited;
    if((visited & ((1u<<20)-1))==0) {
        ++audits;
        PyObject* path=encoded_path(depth);
        PyObject* answer=PyObject_CallFunction(audit_fn,"iOiLL",last,path,s.bits,
            static_cast<long long>(s.low),static_cast<long long>(s.high));
        Py_DECREF(path);
        if(!answer) fail("sampled node omitted the exact slope");
        Py_DECREF(answer);
    }
    if(!positive && !negative) {
        if(span>=17 && s.low<=1 && s.high>=-1) {
            ++terminal_tests;
            PyObject* answer=exact_call(depth,true);
            if(PyObject_IsTrue(answer)) {
                ++hits;
                std::printf("near: last=%d",last);
                for(int i=0;i<depth;++i) std::printf(" (%d,%d,%d)",choices[i].length,choices[i].b,choices[i].coefficient);
                std::printf("\n"); std::fflush(stdout);
            }
            Py_DECREF(answer);
        }
        return;
    }
    // The audited tables bound the contributions of earlier observations
    // based solely on their two remaining coefficient masses.
    if(!checked_cover::possible(positive,negative,s.bits,s.low,s.high)) return;
    const Signed max_abs=std::max(std::abs(s.low),std::abs(s.high));
    if((s.low<=0 && s.high>=0) || (s.high-s.low)*64>max_abs) s=exact_state(depth);
    const bool neg=s.high<0;
    if(!neg && s.low<=0) fail("unresolved sign");
    const Word l=neg ? -s.high : s.low;
    const Word u=neg ? -s.low : s.high;
    for(int c=-negative;c<=positive;++c) {
        if(c==0) continue;
        const int p=positive-std::max(c,0), n=negative-std::max(-c,0);
        Signed left=-room(p)-c*unit, right=room(n)-c*unit;
        if(neg) {const Signed temp=left; left=-right; right=-temp;}
        if(right<=0) continue;
        const int base_shift=52+s.bits-fixed_bits;
        if(compare(Wide(omitted.low)*l,base_shift-omitted.power,right)<=0) fail("gap cap inadequate");
        auto it=gaps.begin();
        if(left>0) {
            it=std::lower_bound(gaps.begin(),gaps.end(),left,[&](const Gap& g,Signed edge) {
                return compare(Wide(g.high)*u,base_shift-g.power,edge)<0;
            });
        }
        for(;it!=gaps.end();++it) {
            const Gap& g=*it;
            const int shift=base_shift-g.power;
            const Wide low_product=Wide(g.low)*l;
            if(compare(low_product,shift,right)>0) break;
            if(depth==0 && root_edges++%shards!=shard) continue;
            if(depth>=13) fail("too many occupied times");
            const Signed low=round_product(low_product,shift,false);
            const Signed high=round_product(Wide(g.high)*u,shift,true);
            choices[depth]={g.length,g.b,c};
            const Signed base=c*unit;
            State next{fixed_bits,base+(neg?-high:low),base+(neg?-low:high)};
            walk(depth+1,p,n,span+g.length,next);
        }
    }
}

int main(int argc,char** argv) {
    if(argc!=2) {std::fprintf(stderr,"usage: fixed_intervals validated-cover.bin < jobs.txt\n"); return 2;}
    const int order=7;
    checked_cover::load(argv[1]);
    Py_Initialize();
    if(PyRun_SimpleString("import sys; sys.path.insert(0, '.')")!=0) fail("python initialization");
    PyObject* helpers=PyImport_ImportModule("exact_helpers");
    if(!helpers) fail("run from the certificate directory");
    refine_fn=PyObject_GetAttrString(helpers,"refine");
    audit_fn=PyObject_GetAttrString(helpers,"audit_interval");
    PyObject* data=PyObject_CallMethod(helpers,"make_gaps","i",cap);
    if(!data) fail("could not build exact gap intervals");
    PyObject* rows=PyTuple_GetItem(data,0);
    for(Py_ssize_t j=0;j<PyList_Size(rows);++j) gaps.push_back(read_gap(PyList_GetItem(rows,j)));
    omitted=read_gap(PyTuple_GetItem(data,1));
    Py_DECREF(data);
    while(std::scanf("%d %d %d",&last,&shard,&shards)==3) {
    if(last<1 || last>order || shard<0 || shard>=shards) return 2;
    root_edges=0; visited=refined=terminal_tests=audits=hits=0;
    walk(0,order-last,order,0,{fixed_bits,last*unit,last*unit});
    std::printf("h=%d last=%d shard=%d/%d edges=%d nodes=%llu refined=%llu terminal=%llu audits=%llu hits=%llu\n",order,last,shard,shards,root_edges,
        (unsigned long long)visited,(unsigned long long)refined,(unsigned long long)terminal_tests,
        (unsigned long long)audits,(unsigned long long)hits);
    std::fflush(stdout);
    if(hits) return 1;
    }
    return 0;
}
