#include "StereoMatrixIR.h"
#include <cstdio>
#include <limits>
extern bool tracking;
extern std::size_t allocations;
using skell::match::StereoMatrixIR;
int main(){
 int cases=0;
 for(std::size_t taps:{1u,15u,16u,17u,39u,129u,513u}){
  constexpr std::size_t n=1701;
  std::array<std::vector<float>,4> h;
  for(std::size_t c=0;c<4;++c){h[c].resize(taps);for(std::size_t j=0;j<taps;++j)h[c][j]=static_cast<float>(.035*std::cos((j+1)*(.11+.07*c))*std::exp(-.013*j));}
  std::vector<float> l(n),r(n),a,b,expectL(n),expectR(n);
  for(std::size_t j=0;j<n;++j){l[j]=static_cast<float>(.2*std::sin(j*.17));r[j]=static_cast<float>(.3*std::cos(j*.23));}
  for(std::size_t i=0;i<n;++i)for(std::size_t j=0;j<std::min(taps,i+1);++j){expectL[i]+=h[0][j]*l[i-j]+h[1][j]*r[i-j];expectR[i]+=h[2][j]*l[i-j]+h[3][j]*r[i-j];}
  for(std::size_t block:{1u,7u,16u,127u,512u}){
   StereoMatrixIR<16> p;
   if(!p.prepare(h[0].data(),h[1].data(),h[2].data(),h[3].data(),taps))return 1;
   a=l;b=r;
   tracking=true;
   for(std::size_t i=0;i<n;i+=block)if(!p.process(a.data()+i,b.data()+i,std::min(block,n-i)))return 2;
   p.reset();
   tracking=false;
   if(allocations)return 3;
   for(std::size_t i=0;i<n;++i)if(std::abs(a[i]-expectL[i])>2e-6f||std::abs(b[i]-expectR[i])>2e-6f)return 4;
   std::fill(a.begin(),a.end(),0.f);std::fill(b.begin(),b.end(),0.f);
   p.process(a.data(),b.data(),n);
   for(std::size_t i=0;i<n;++i)if(a[i]!=0||b[i]!=0)return 5;
   ++cases;
  }
 }
 StereoMatrixIR<16> p;float identity=1,zero=0;
 if(p.process(&identity,&zero,1))return 6;
 if(!p.prepare(&zero,&identity,&identity,&zero,1))return 7;
 float l=.25f,r=-.5f;if(!p.process(&l,&r,1)||l!=-.5f||r!=.25f)return 8;
 if(p.process(&l,&l,1))return 9;
 float bad=std::numeric_limits<float>::quiet_NaN();
 if(p.prepare(&bad,&zero,&zero,&zero,1)||p.process(&l,&r,1))return 10;
 std::printf("%d stereo-matrix convolution/block/reset cases passed; zero callback allocations\n",cases);
}

