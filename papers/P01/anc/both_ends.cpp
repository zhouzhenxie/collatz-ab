// Independent short-span audit. Peel two end digits at each step.
// Compile with g++ -O3 -std=c++17 and run check_both.py.
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
using Z=__int128_t;
using U=__uint128_t;
constexpr int h=24;
std::string dec(U x){return x<10 ? std::to_string((int)x):dec(x/10)+std::to_string(int(x%10));}
int inv(int a,int b){int j=1;while(a*j%b!=1){++j;assert(j<b);} return j;}
Z powers[81];
struct pair_step{
  int leftmod,rightmod,li,ri;
  Z d,tail;
};
int digit(Z s,int mult,int mod){
  int c=(int(s%mod)*mult)%mod;
  if(c<0)c+=mod;
  if(c>mod/2)c-=mod;
  return c;
}
int main(){
  powers[0]=1;
  for(int i=1;i<=80;i++)powers[i]=3*powers[i-1];
  for(int n=2;n<=17;n++){
    U best=~U(0);
    uint64_t total=0,balanced=0;
    for(int word=0;word<(1<<n);word++){
      int p[18]={0},b[18]={0};
      U slope=1,constant=0;
      std::string labels;
      for(int i=0;i<n;i++){
        int B=(word>>i)&1,odd=4+B;
        labels+=B?'B':'A';
        p[i+1]=p[i]+odd;b[i+1]=b[i]+odd+2;
        const U a=B?243:81;
        // Only the low b[n]<=119 bits matter throughout this computation.
        constant=constant*a+(U(B?211:65)<<b[i]);slope*=a;
      }
      U inverse=1;
      for(int j=0;j<7;j++) inverse*=2-inverse*slope;
      U D=U(1)<<b[n];
      U start=(-constant*inverse)&(D-1);
      assert(start>0 && ((slope*start+constant)&(D-1))==0);
      if(start<best)best=start;
      if(n==17)continue;
      auto Kmax=(4*h*D-1)/start;
      assert(Kmax<(1u<<30));total+=uint64_t(Kmax);
      pair_step table[9];
      for(int l=0,r=n;l<r;l++,r--){
        int q=1<<(b[r]-b[r-1]),m=int(powers[p[l+1]-p[l]]);
        Z d=Z(1)<<(b[r]-b[l]),tail=powers[p[r]-p[l+1]];
        table[l]={m,q,inv(int(d%m),m),inv(int(tail%q),q),d,tail};
      }
      for(int k=1;k<=int(Kmax);k++){
        Z s=k;
        int pos=0,neg=0;
        bool ok=true;
        int c[17]={0};
        auto take=[&](int j,int coeff){
          c[j]=coeff;
          if(!coeff && (!j || j==n))return false;
          if(coeff>0)pos+=coeff;
          else neg-=coeff;
          return pos<=h && neg<=h;
        };
        for(int l=0,r=n;l<r;l++,r--){
          const auto& step=table[l];
          int a=digit(s,step.li,step.leftmod);
          if(!take(l,a)){ok=false;break;}
          s=(s-a*step.d)/step.leftmod;
          // tail<=3^76 and the digit is bounded by 24 before multiplication.
          int z=digit(s,step.ri,step.rightmod);
          if(!take(r,z)){ok=false;break;}
          s=(s-z*step.tail)/step.rightmod;
        }
        if(!ok)continue;
        if(!(n&1)){
          if(s>h || s<-h || !take(n/2,int(s)))continue;
        }else if(s!=0)continue;
        if(pos!=neg)continue;
        ++balanced;
        std::cout<<"candidate "<<labels<<" "<<k;
        for(int j=0;j<=n;j++)std::cout<<" "<<c[j];
        std::cout<<"\n";
      }
    }
    std::cout<<"n="<<n<<" words="<<(1<<n)<<" slope_numerators="<<total
             <<" balanced="<<balanced<<" min="<<dec(best)<<"\n";
  }
}
