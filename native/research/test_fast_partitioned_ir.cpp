#include "PartitionedIR.h"
#include <cassert>
#include <cstdio>
#include <limits>
using skell::match::PartitionedIR;
template<std::size_t P> static double check(){
 double worst=0;for(std::size_t n:{1u,7u,8u,9u,127u,128u,129u,513u,4097u}){
  std::vector<float> h(n),x(6000),y(x.size());for(std::size_t i=0;i<n;++i)h[i]=float(.02*std::sin(.19*i)*std::exp(-double(i)/1024));h[0]+=.25f;
  for(std::size_t i=0;i<x.size();++i)x[i]=float(.1*std::sin(.071*i)+.17*std::cos(.213*i));
  x[1023]=0;
  PartitionedIR<P> ir;ir.prepare(h.data(),n);for(std::size_t i=0;i<x.size();++i){double ref=0;for(std::size_t j=0;j<std::min(n,i+1);++j)ref+=double(h[j])*x[i-j];const float z=ir.process(i==1023?std::numeric_limits<float>::quiet_NaN():x[i]);y[i]=z;worst=std::max(worst,std::abs(z-ref));assert(std::abs(z-ref)<3e-6);}
  ir.reset();for(std::size_t i=0;i<x.size();++i)assert(ir.process(x[i])==y[i]);
 }
 return worst;
}
int main(){const auto a=check<64>(),b=check<128>(),c=check<256>();std::printf("fast FIR direct-reference max error %.9g; reset and nonfinite-input checks passed\n",std::max({a,b,c}));}
