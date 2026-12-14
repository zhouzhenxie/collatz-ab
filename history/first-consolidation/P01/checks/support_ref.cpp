// A second traversal checks all mask inclusions before using the masks.
#define AUDIT
#include "support.cpp"
static void verify_cover(){
    // Geometric inclusion check, using endpoint inequalities directly.
    for(int d=0;d<=K;d++) for(int p=0;p<=6;p++) for(int n=0;n<=7;n++){
        auto& src=mask[d][p][n];
        if(!p&&!n) assert(src.has(0)&&src.has(-1));
        for(int k=0;k<int(src.a.size());k++) for(U b=src.a[k];b;b&=b-1){
            int j=64*k+__builtin_ctzll(b)-8*T;
            for(int c=-(7-n);c<=6-p;c++){
                if(c&&d==K)continue;
                auto& target=mask[d+(c!=0)][p+(c>0?c:0)][n+(c<0?-c:0)];
                for(auto [u,v]: {std::pair{128,243},std::pair{64,81}}){
                    long long r=1LL*(j-c*T)*u,s=r+u;
                    long long a=r/v-(r%v<0),b=s/v+(s%v>0);
                    assert(a*v<=r&&r<(a+1)*v&&(b-1)*v<s&&s<=b*v);
                    for(long long h=a;h<b;h++)assert(target.has(h));
                }
            }
        }
    }
}
using W=int64_t;
constexpr int frac=55;
constexpr W unit=W(1)<<frac;
struct Ratio{ W lo,hi; int bits; int a=0,b=0; };
static Ratio mult(Ratio r,int t,int u){
    I l=I(t)*r.lo/u,h=(I(t)*r.hi+u-1)/u;
    int s=r.bits;
    if(h>=I(1)<<63){l/=2;h=(h+1)/2;s--;}
    assert(l>0&&h<(I(1)<<63)&&s>=0);
    assert(s>1 || l>=(I(1)<<61));
    return {W(l),W(h),s};
}
static std::vector<Ratio> list;
static void make_ratios(){
    Ratio a{W(1)<<62,W(1)<<62,62};
    for(int j=0;j<=175;j++){
        if(a.bits<=1)break;
        Ratio v=a;
        for(int b=0;;b++){
            if(v.bits<=1)break;
            v.a=j;v.b=b;if(j||b)list.push_back(v);
            v=mult(v,243,128);
        }
        a=mult(a,81,64);
    }
    assert(a.bits<=1 || (a.lo>>a.bits)>14*unit);
    std::sort(list.begin(),list.end(),[](Ratio a,Ratio b){return (I(a.lo)<<b.bits)<(I(b.lo)<<a.bits);});
    for(int i=1;i<int(list.size());i++) assert((I(list[i-1].hi)<<list[i].bits)<(I(list[i].lo)<<list[i-1].bits));
    assert(list.back().lo>(I(14)*unit<<list.back().bits));
}
static U calls[16],hits,rechecks; static int first_d,coeff[16]; static Ratio chosen[16];
constexpr W slack=unit>>precision;
static int latest;
static void enumerate(int d,int p,int n,W l,W h){
    calls[d]++;
    assert(-8*unit<l&&l<=h&&h<8*unit);
    if(d<=K){
        int a=l>>(frac-F),b=h>>(frac-F);
        if(b-a<10){
            bool covered=false;
            for(int i=a;i<=b;i++)covered|=mask[d][p][n].has(i);
            if(!covered)return;
        }
    }
    assert(l>0||h<0);
    bool neg=h<0;
    if(neg){auto u=l;l=-h;h=-u;}
    for(int c=-n;c<=p;c++)if(c){
        int r=p-(c>0?c:0),s=n+(c<0?c:0);
        if((r>0)+(s>0)>=d)continue;
        // Every remaining term has slope ratio <4/5.
        W a=-W(r)*unit*4/5-c*unit-1-slack,b=W(s)*unit*4/5-c*unit+1+slack;
        if(neg){W u=a;a=-b;b=-u;}
        if(b<=0)continue;
        auto it=list.begin();
        if(a>0)it=std::lower_bound(it,list.end(),a,[&](Ratio t,W target){
            return I(h)*t.hi<I(target)<<t.bits;
        });
        for(;it!=list.end();++it){
            Ratio t=*it;
            I x=I(l)*t.lo;
            if(x>I(b)<<t.bits)break;
            I y=(I(h)*t.hi+((I(1)<<t.bits)-1))>>t.bits;
            x>>=t.bits;
            if(neg){I u=x;x=-y;y=-u;}
            x+=c*unit;y+=c*unit;
            if(!r&&!s){
                if(x<=slack&&y>=-slack){
                    rechecks++;
                    I lo=latest*Q,hi=latest*Q;
                    for(int i=first_d;i>=d;i--){
                        Ratio z=i==d?t:chosen[i];
                        for(int k=0;k<z.b+z.a;k++){
                            I factor=k<z.b?243:81;
                            int bits=k<z.b?7:6;
                            assert(lo>=-32*Q&&hi<=32*Q);
                            lo=lo*factor>>bits;
                            hi=(hi*factor+((1<<bits)-1))>>bits;
                        }
                        lo+=(i==d?c:coeff[i])*Q;
                        hi+=(i==d?c:coeff[i])*Q;
                    }
                    if(lo<=tol&&hi>=-tol)hits++;
                }
            }else{
                assert(-8*unit<x&&y<8*unit);
                chosen[d]=t;coeff[d]=c;enumerate(d-1,r,s,W(x),W(y));
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==2);int m=std::atoi(argv[1]);assert(3<=m&&m<=14);
    build();verify_cover();make_ratios();
    first_d=m-1;
    for(int mass=1;mass<=7;mass++)for(latest=1;latest<=mass;latest++)
        enumerate(m-1,mass-latest,mass,latest*unit,latest*unit);
    printf("cross-check %d bits %d depth %d gaps %zu\n",m,F,K,list.size());
    for(int d=m-1;d>=1;d--)printf("%d %llu\n",m-d,(unsigned long long)calls[d]);
    printf("rechecked %llu ",(unsigned long long)rechecks);printf("near %llu\n",(unsigned long long)hits);
    assert(hits==0);
}
