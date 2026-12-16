#pragma once
#include "PartitionedIR.h"
#include <SkellCore/intelligence/MatchSparseEcho.h>
namespace skell::match {
// Short stereo matrix followed by long filtered echoes. Research only.
class StagedWetTransfer {
public:
 using Echo=skellcore::soundmatch::MatchSparseEcho;
 bool prepare(const float* h,std::size_t len,std::size_t lead,int rate,const Echo::Recipe& r) {
  ready=false;
  if(!h||len<1||len>4096||lead>=len||lead>512||rate!=r.rate)return false;
  for(int ch=0;ch<2;++ch){double sum=0;for(int in=0;in<2;++in)for(std::size_t i=0;i<len;++i){auto v=h[(in*2+ch)*len+i];if(!std::isfinite(v))return false;sum+=std::abs(v);}if(sum>32)return false;}
  try{for(int j=0;j<4;++j)filters[j].prepare(h+j*len,len);if(!echo.prepare(rate,r))return false;}catch(const std::exception&){return false;}
  latency=lead;reset();ready=true;return true;
 }
 void reset() noexcept {for(auto& f:filters)f.reset();echo.reset();}
 std::size_t latencyFrames()const noexcept{return latency;}
 bool process(float& l,float& r)noexcept {
  if(!ready||!std::isfinite(l)||!std::isfinite(r))return false;
  const float a=filters[0].process(l)+filters[2].process(r),b=filters[1].process(l)+filters[3].process(r);
  if(!std::isfinite(a)||!std::isfinite(b))return false;
  const auto y=echo.process(a,b);l=y[0];r=y[1];return std::isfinite(l)&&std::isfinite(r);
 }
private:
 std::array<PartitionedIR<128>,4> filters;Echo echo;std::size_t latency=0;bool ready=false;
};
}
