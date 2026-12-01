#include "TieredIR.h"
#include <cstdio>
#include <memory>
#include <limits>
extern bool tracking;
extern std::size_t allocations;
int main(){
 int cases=0;
 for(std::size_t taps:{1u,256u,1024u,1025u,8192u,8193u,33001u}){
  std::vector<float> h(taps,0.f);
  for(std::size_t j:{0u,255u,256u,1023u,1024u,3077u,8191u,8192u,10017u,32768u})if(j<taps)h[j]=static_cast<float>(.2*std::cos(j*.135));
  const std::size_t n=taps+1300;
  std::vector<float> x(n),expected(n,0.f),actual(n);
  for(std::size_t j=0;j<1200;++j)x[j]=static_cast<float>(.1*std::sin(j*.17));
  for(std::size_t j=0;j<taps;++j)if(h[j]!=0.f)for(std::size_t i=0;i<1200&&i+j<n;++i)expected[i+j]+=h[j]*x[i];
  auto p=std::make_unique<skell::match::TieredIR>();
  p->prepare(h.data(),taps);
  tracking=true;
  for(std::size_t j=0;j<n;++j)actual[j]=p->process(x[j]);
  p->reset();
  tracking=false;
  if(allocations)return 1;
  float worst=0;
  for(std::size_t j=0;j<n;++j)worst=std::max(worst,std::abs(actual[j]-expected[j]));
  if(worst>2e-6f)return 2;
  for(std::size_t j=0;j<n;++j)if(p->process(0.f)!=0.f)return 3;
  std::printf("taps %zu max absolute residual %.9g\n",taps,worst);++cases;
 }
 std::printf("%d nonuniform boundary/reset cases passed; zero callback allocations\n",cases);
}

