// Seven-term balanced sums. Use assertions and GCC/Clang on a 64-bit platform.
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <algorithm>
#ifdef NDEBUG
#error "Assertions are required"
#endif
using I=__int128_t;
using U=uint64_t;
#ifndef BITS
#define BITS 17
#endif
#ifndef DEPTH
#define DEPTH 4
#endif
constexpr int F=BITS,T=1<<F, K=DEPTH,H=110;
static_assert(F>=6&&F<=20&&K>=1&&K<=4&&(-3>>1)==-2);
// Lower rounding and signed cell indexing require arithmetic right shifts.
static_assert((I(-3) >> 1) == -2 && (int64_t(-3) >> 1) == -2);
constexpr int precision=45;
constexpr I Q=I(1)<<H,tol=I(1)<<(H-precision);
static int fl(int a,int b){return a>=0?a/b:-((-a+b-1)/b);}
struct Cover {
    std::vector<U> a;
    static constexpr int offset=8*T;
    void init(){a.resize(16*T/64);}
    inline bool has(int i) const{assert(-offset<=i&&i<offset);return (a[(i+offset)>>6]>>((i+offset)&63))&1;}
    inline void put(int i){assert(-offset<=i&&i<offset);a[(i+offset)>>6]|=U(1)<<((i+offset)&63);}
    inline void send(int i){
        for(auto z:{std::pair{64,81},std::pair{128,243}}){
            int x=fl(z.first*i,z.second),y=fl(z.first*(i+1)-1,z.second);
            put(x); put(y);
        }
    }
    inline bool possible(I l,I h)const{
        int i=l>>(H-F),j=h>>(H-F);
        if(j-i>4)return true;
        for(int k=i;k<=j;k++)if(has(k))return true;
        return false;
    }
};
Cover mask[K+1][8][8];
static void build(){
    for(int d=0;d<=K;d++)for(int p=0;p<=6;p++)for(int n=0;n<=7;n++){
        auto& dest=mask[d][p][n];dest.init();
        if(!p&&!n){dest.put(-1);dest.put(0);continue;}
        if((p!=0)+(n!=0)>d) continue;
        for(int c=-n;c<=p;c++)if(c){
            int a=p-std::max(c,0),b=n+std::min(c,0);
            if((a!=0)+(b!=0)>d-1)continue;
            auto& src=mask[d-1][a][b];
            for(int k=0;k<int(src.a.size());++k){
                U v=src.a[k];
                while(v){dest.send(64*k+__builtin_ctzll(v)-Cover::offset-c*T);v&=v-1;}
            }
        }
        for(int i=7*T-1;i>=0;--i){
            if(dest.has(i))dest.send(i);
            if(dest.has(-i-1))dest.send(-i-1);
        }
    }
}
struct Count{
 U nodes[15]{}, branched[15]{},terms=0;
 int maxspan=0;
};
static inline I grow(I y,int t){assert(-32*Q<=y&&y<=32*Q);return (y*(t?243:81))>>(t+6);}
static inline I upper(I y,int t){return -grow(-y,t);}
static inline bool room(I l,I h,int p,int n){return l*81<=I(n)*64*Q+81*tol && -h*81<=I(p)*64*Q+81*tol;}
static void walk(int d,int p,int n,I l,I h,int span,Count& count){
    assert(-8*Q<l&&l<=h&&h<8*Q);
    ++count.nodes[d];
    if(d<=K&&!mask[d][p][n].possible(l,h))return;
    ++count.branched[d];
    assert(d>=1&&(l>0||h<0));
    assert(span<2000);
    for(int a=0; ;a++){
        if(a){l=grow(l,0);h=upper(h,0);}
        if(l>n*Q+tol||-h>p*Q+tol)break;
        I x=l,y=h;
        for(int b=0; ;b++){
            if(b){x=grow(x,1);y=upper(y,1);}
            if(x>n*Q+tol||-y>p*Q+tol)break;
            if(!a&&!b)continue;
            assert(-32*Q<=x&&y<=32*Q);
            int r=span+a+b;
            for(int c=-n;c<=p;c++)if(c){
                int u=p-std::max(c,0),v=n+std::min(c,0);
                if((u!=0)+(v!=0)>=d) continue;
                I z=x+c*Q,w=y+c*Q;
                if(!u&&!v){
                    if(z<=tol&&w>=-tol){
                        ++count.terms;count.maxspan=std::max(count.maxspan,r);
                    }
                }else if(room(z,w,u,v)) walk(d-1,u,v,z,w,r,count);
            }
        }
    }
}
#ifndef AUDIT
int main(int argc,char**argv){
    assert(argc==2);
    int s=std::atoi(argv[1]);assert(s>=2&&s<=14);
    build();Count ct;
    for(int mass=1;mass<=7;mass++)for(int c=1;c<=mass;c++)
        walk(s-1,mass-c,mass,c*Q,c*Q,0,ct);
    printf("support %d, bits %d, depth %d\n",s,F,K);
    for(int d=s-1;d>0;--d)printf("%d %llu %llu\n",s-d,(unsigned long long)ct.nodes[d],(unsigned long long)ct.branched[d]);
    printf("near %llu span %d\n",(unsigned long long)ct.terms,ct.maxspan);
    assert(ct.terms==0);
}
#endif
