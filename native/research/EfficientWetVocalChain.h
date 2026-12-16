#pragma once
#include "CausalRefinedVocalChain.h"
#include "PeriodicWetTransfer.h"
#include "StereoPartitionedIR.h"
#include <SkellCore/intelligence/MatchSparseEcho.h>
namespace skell::match {
// Complete source-only research chain. All phase clocks and detector states
// start at the first valid upstream frame; no reference enters process().
class EfficientWetVocalChain {
public:
 using Echo=skellcore::soundmatch::MatchSparseEcho;
 struct Plan {int lead=0;double frequency=0;const PeriodicWetTransfer::Tap* taps=nullptr;std::size_t count=0;VocalRefinementSettings finish;};
 bool prepare(const float* h,std::size_t length,int kind,std::size_t lead,int rate,const VocalRefinementSettings& cfg,const Plan& wet,const Echo::Recipe* echoPlan,const VocalRefinementSettings& tail,const Echo::Recipe* directPlan=nullptr,const float* residual=nullptr,std::size_t residualLength=0,const float* eq=nullptr,std::size_t eqLength=0,bool tiered=true){
  ready=false;if(!main.prepare(h,length,kind,lead,rate,cfg)||!mod.prepare(rate,wet.lead,wet.frequency,wet.taps,wet.count)||!finish.prepare(rate,wet.finish))return false;
  useEcho=echoPlan!=nullptr;useDirect=directPlan!=nullptr;useResidual=residual!=nullptr;if((useDirect||useResidual)&&!useEcho)return false;
  if(useResidual!=(residualLength!=0)||residualLength>16384)return false;
  if(useResidual){for(int ch=0;ch<2;++ch){double sum=0;for(int i=0;i<2;++i)for(std::size_t j=0;j<residualLength;++j){float v=residual[(i*2+ch)*residualLength+j];if(!std::isfinite(v))return false;sum+=std::abs(v);}if(sum>32)return false;}try{diffuse.prepare(residual,residualLength,tiered);}catch(const std::exception&){return false;}}
  useEq=eq!=nullptr;if(useEq!=(eqLength!=0)||eqLength>257||(useEq&&!useEcho))return false;
  if(useEq){double sum=0;for(std::size_t i=0;i<eqLength;++i){if(!std::isfinite(eq[i]))return false;sum+=std::abs(eq[i]);}if(sum>8)return false;try{for(auto& f:eqFilter)f.prepare(eq,eqLength);}catch(const std::exception&){return false;}}
  if(useEcho&&(!echo.prepare(rate,*echoPlan)||!tailFinish.prepare(rate,tail)))return false;
  if(useDirect&&!directEcho.prepare(rate,*directPlan))return false;
  directDelay=std::size_t(mod.latencyFrames()+finish.latencyFrames());if(directDelay>directHistory.size())return false;reset();ready=true;return true;
 }
 void reset()noexcept{main.reset();mod.reset();finish.reset();if(useEcho){echo.reset();tailFinish.reset();}if(useDirect)directEcho.reset();if(useResidual)diffuse.reset();if(useEq)for(auto& f:eqFilter)f.reset();dry.fill({0,0});directHistory.fill({0,0});pos=directPos=0;seen.fill(0);}
 std::size_t latencyFrames()const noexcept{return main.latencyFrames()+mod.latencyFrames()+finish.latencyFrames()+(useEcho?tailFinish.latencyFrames():0);}
 bool process(float& l,float& r)noexcept{
  if(!ready||!main.process(l,r))return false;
  if(seen[0]<main.latencyFrames()){++seen[0];l=r=0;return true;}
  std::array<float,2> direct{};if(useDirect){direct=directEcho.process(l,r);if(directDelay){const auto prev=directHistory[directPos];directHistory[directPos]=direct;if(++directPos==directDelay)directPos=0;direct=prev;}}
  float dl=l,dr=r;if(!mod.process(l,r))return false;
  const auto lead=std::size_t(mod.latencyFrames());if(lead){const auto prev=dry[pos];dry[pos]={dl,dr};if(++pos==lead)pos=0;dl=prev[0];dr=prev[1];if(seen[1]<lead){++seen[1];l=r=0;return true;}}
  if(!finish.process(dl,dr,l,r))return false;
  if(seen[2]<std::size_t(finish.latencyFrames())){++seen[2];l=r=0;return true;}
  if(!useEcho)return true;
  dl=l;dr=r;const auto wet=echo.process(l,r);l=wet[0]+direct[0];r=wet[1]+direct[1];if(useResidual){const auto z=diffuse.process(dl,dr);l+=z[0];r+=z[1];}if(useEq){l=eqFilter[0].process(l);r=eqFilter[1].process(r);}return tailFinish.process(dl,dr,l,r);
 }
private:
 CausalRefinedVocalChain main;PeriodicWetTransfer mod;CausalVocalRefinement finish,tailFinish;Echo echo,directEcho;StereoTieredIR diffuse;std::array<PartitionedIR<64>,2> eqFilter;std::array<std::array<float,2>,576> directHistory{};std::size_t directDelay=0,directPos=0;std::array<std::array<float,2>,512> dry{};std::size_t pos=0;std::array<std::size_t,3> seen{};bool ready=false,useEcho=false,useDirect=false,useResidual=false,useEq=false;
};
}
