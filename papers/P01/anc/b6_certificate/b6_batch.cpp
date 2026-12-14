#include <Python.h>
#include "reachable.hpp"
#include "fine_reachable.hpp"
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <limits>
#include <vector>

struct Gap { int length, bs; double lo, hi; };
struct Step { int length, bs, coefficient; };
std::vector<Gap> gaps;
std::array<Step, 20> path;
std::array<uint64_t, 20> nodes{};
int last_weight, shard, shards, order;
long long first_edge = 0, hits = 0, refinements = 0;
double omitted;
PyObject* exact_helper;
constexpr double inf = std::numeric_limits<double>::infinity();
constexpr double epsilon = 0x1p-89;  // larger than 20/m17
constexpr int cap = 512;
double down(double x) {return std::nextafter(x, -inf);}
double up(double x) {return std::nextafter(x, inf);}

void exact(int depth, double& lo, double& hi, bool terminal) {
    ++refinements;
    PyObject* steps = PyList_New(depth);
    for(int j=0;j<depth;++j) {
        auto s=path[j];
        PyList_SET_ITEM(steps,j,Py_BuildValue("(iii)",s.length,s.bs,s.coefficient));
    }
    PyObject* ans=PyObject_CallFunction(exact_helper, "iO",last_weight,steps);
    Py_DECREF(steps);
    if(!ans) {PyErr_Print();std::abort();}
    double y=PyFloat_AsDouble(PyTuple_GetItem(ans,0));
    bool near=PyObject_IsTrue(PyTuple_GetItem(ans,1));
    Py_DECREF(ans);
    lo=down(y);hi=up(y);
    if(terminal && near) {
        ++hits;
        std::printf("near %d",last_weight);
        for(int j=0;j<depth;++j) {
            auto s=path[j]; std::printf(" %d,%d,%d",s.length,s.bs,s.coefficient);
        }
        std::printf("\n");std::fflush(stdout);
    }
}
void search(int depth,int pos,int neg,int span,double lo,double hi) {
    ++nodes[depth];
    if(!pos && !neg) {
        if(span>=17 && lo<=epsilon && hi>=-epsilon) exact(depth,lo,hi,true);
        return;
    }
    if((lo<=0 && hi>=0) || hi-lo>.01*std::max(std::abs(lo),std::abs(hi))) {
        exact(depth,lo,hi,false);
    }
    if(!(lo>0 || hi<0)) {std::fprintf(stderr,"unexpected exact precision\n");std::abort();}
    if(!reachable::possible(pos,neg,lo,hi)) return;
    if(!fine_reachable::possible(pos,neg,lo,hi)) return;
    bool negative=hi<0;
    double ylo=negative?-hi:lo, yhi=negative?-lo:hi;
    for(int c=-neg;c<=pos;++c) {
        if(!c) continue;
        int p=pos-std::max(0,c), n=neg-std::max(0,-c);
        // q=64/81 < 13/16. These coefficients and baseline endpoints are dyadic.
        double lhs=down((-13.*p/16.-c)-epsilon);
        double rhs=up((13.*n/16.-c)+epsilon);
        if(negative) {double old=lhs;lhs=-rhs;rhs=-old;}
        if(rhs<=0) continue;
        double lower=lhs<=0?0:down(lhs/yhi), upper=up(rhs/ylo);
        if(!(upper<omitted)) {
            std::fprintf(stderr,"gap cap inadequate %.20g at span %d\n",upper,span);
            std::abort();
        }
        auto it=std::lower_bound(gaps.begin(),gaps.end(),lower,
            [](const Gap& g,double edge){return g.hi<edge;});
        for(;it!=gaps.end() && it->lo<=upper;++it) {
            if(!depth && first_edge++%shards!=shard) continue;
            if(depth>=2*order-1) std::abort();
            const auto& g=*it;
            path[depth]={g.length,g.bs,c};
            double newlo=down(std::fma(lo,negative?g.hi:g.lo,c));
            double newhi=up(std::fma(hi,negative?g.lo:g.hi,c));
            search(depth+1,p,n,span+g.length,newlo,newhi);
        }
    }
}
void build() {
    double alo=1, ahi=1;
    const double a=81./64., b=243./128.;
    for(int i=0;i<=cap;++i) {
        double lo=alo,hi=ahi;
        for(int j=0;j<=cap-i;++j) {
            if(i+j) gaps.push_back({i+j,j,lo,hi});
            lo=down(lo*b);hi=up(hi*b);
        }
        alo=down(alo*a);ahi=up(ahi*a);
    }
    omitted=alo;
    std::sort(gaps.begin(),gaps.end(),[](const Gap& u,const Gap& v){return u.lo<v.lo;});
    for(size_t i=1;i<gaps.size();++i) assert(gaps[i-1].hi<gaps[i].lo);
}
int main(int argc,char**argv) {
    if(argc!=5 && argc!=6) return 2;
    order=std::atoi(argv[4]); if(order<5 || order>6) return 2;
    last_weight=std::atoi(argv[1]);shard=std::atoi(argv[2]);shards=std::atoi(argv[3]);
    if(last_weight<1 || last_weight>order || shard<0 || shard>=shards) return 2;
    build();
    reachable::make(order);
    fine_reachable::make();
    Py_Initialize();
    int ok=PyRun_SimpleString(
        "def refine(last, steps):\n"
        "    num, k = last, 0\n"
        "    for l,b,c in steps:\n"
        "        k += 6*l+b\n"
        "        num = num*3**(4*l+b)+(c<<k)\n"
        "    assert num != 0\n"
        "    return num/(1<<k), abs(num)*22265218824390426280160580303 <= 24*(1<<k)\n");
    if(ok!=0) return 2;
    exact_helper=PyObject_GetAttrString(PyImport_AddModule("__main__"),"refine");
    auto run=[&]() {
    nodes.fill(0);first_edge=0;hits=0;refinements=0;
    search(0,order-last_weight,order,0,last_weight,last_weight);
    std::printf("c=%d shard=%d/%d first=%lld refined=%lld near=%lld nodes",last_weight,
            shard,shards,first_edge,refinements,hits);
    for(auto k:nodes) std::printf(" %llu",(unsigned long long)k);
    std::printf("\n");
    std::fflush(stdout);
    };
    if (argc==6) {
        while(std::scanf("%d %d %d",&last_weight,&shard,&shards)==3) {
            if(last_weight<1 || last_weight>order || shard<0 || shard>=shards) return 2;
            run();
        }
    } else run();
}
