#pragma once
#include "CausalRefinedVocalChain.h"
#include "PeriodicWetTransfer.h"
#include <SkellCore/intelligence/MatchSparseEcho.h>
namespace skell::match {
// Complete source-only research chain. All phase clocks and detector states
// start at the first valid upstream frame; no reference enters process().
class PeriodicWetVocalChain {
public:
 using Echo=skellcore::soundmatch::MatchSparseEcho;
 struct Plan {int lead=0;double frequency=0;const PeriodicWetTransfer::Tap* taps=nullptr;std::size_t count=0;VocalRefinementSettings finish;};
 bool prepare(const float* h,std::size_t length,int kind,std::size_t lead,int rate,const VocalRefinementSettings& cfg,const Plan& wet,const Echo::Recipe* echoPlan,const VocalRefinementSettings& tail){
  ready=false;if(!main.prepare(h,length,kind,lead,rate,cfg)||!mod.prepare(rate,wet.lead,wet.frequency,wet.taps,wet.count)||!finish.prepare(rate,wet.finish))return false;
  useEcho=echoPlan!=nullptr;if(useEcho&&(!echo.prepare(rate,*echoPlan)||!tailFinish.prepare(rate,tail)))return false;reset();ready=true;return true;
 }
 void reset()noexcept{main.reset();mod.reset();finish.reset();if(useEcho){echo.reset();tailFinish.reset();}dry.fill({0,0});pos=0;seen.fill(0);}
 std::size_t latencyFrames()const noexcept{return main.latencyFrames()+mod.latencyFrames()+finish.latencyFrames()+(useEcho?tailFinish.latencyFrames():0);}
 bool process(float& l,float& r)noexcept{
  if(!ready||!main.process(l,r))return false;
  if(seen[0]<main.latencyFrames()){++seen[0];l=r=0;return true;}
  float dl=l,dr=r;if(!mod.process(l,r))return false;
  const auto lead=std::size_t(mod.latencyFrames());if(lead){const auto prev=dry[pos];dry[pos]={dl,dr};if(++pos==lead)pos=0;dl=prev[0];dr=prev[1];if(seen[1]<lead){++seen[1];l=r=0;return true;}}
  if(!finish.process(dl,dr,l,r))return false;
  if(seen[2]<std::size_t(finish.latencyFrames())){++seen[2];l=r=0;return true;}
  if(!useEcho)return true;
  dl=l;dr=r;const auto wet=echo.process(l,r);l=wet[0];r=wet[1];return tailFinish.process(dl,dr,l,r);
 }
private:
 CausalRefinedVocalChain main;PeriodicWetTransfer mod;CausalVocalRefinement finish,tailFinish;Echo echo;std::array<std::array<float,2>,512> dry{};std::size_t pos=0;std::array<std::size_t,3> seen{};bool ready=false,useEcho=false;
};
}
