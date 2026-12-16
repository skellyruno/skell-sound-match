#pragma once
#include "StagedWetTransfer.h"
#include "CausalRefinedVocalChain.h"
namespace skell::match {
// Each wet stage preserves its calibrated FIR lead and peak-guard latency.
// Start its detector only when upstream samples are valid, rather than
// silently advancing time-dependent processors through startup padding.
class StagedWetSection {
public:
 bool prepare(const float* h,std::size_t length,std::size_t lead,int rate,const StagedWetTransfer::Echo::Recipe& echo,const VocalRefinementSettings& cfg){
  ready=false;if(lead>dry.size()||!transfer.prepare(h,length,lead,rate,echo)||!finish.prepare(rate,cfg))return false;
  delay=lead;reset();ready=true;return true;
 }
 void reset()noexcept{transfer.reset();finish.reset();dry.fill({0,0});pos=filled=0;}
 std::size_t latencyFrames()const noexcept{return delay+finish.latencyFrames();}
 bool process(float& l,float& r)noexcept{
  if(!ready)return false;
  float dl=l,dr=r;if(!transfer.process(l,r))return false;
  if(delay){const auto prev=dry[pos];dry[pos]={dl,dr};if(++pos==delay)pos=0;dl=prev[0];dr=prev[1];if(filled<delay){++filled;l=r=0;return true;}}
  return finish.process(dl,dr,l,r);
 }
private:
 StagedWetTransfer transfer;CausalVocalRefinement finish;std::array<std::array<float,2>,512> dry{};std::size_t delay=0,pos=0,filled=0;bool ready=false;
};
class StagedWetVocalChain {
public:
 struct WetPlan {const float* kernel=nullptr;std::size_t length=0,lead=0;StagedWetTransfer::Echo::Recipe echo;VocalRefinementSettings finish;};
 bool prepare(const float* h,std::size_t length,int kind,std::size_t lead,int rate,const VocalRefinementSettings& cfg,const WetPlan* wet,std::size_t count){
  ready=false;if(count>sections.size()||(count&&!wet)||!main.prepare(h,length,kind,lead,rate,cfg))return false;
  for(std::size_t i=0;i<count;++i)if(!sections[i].prepare(wet[i].kernel,wet[i].length,wet[i].lead,rate,wet[i].echo,wet[i].finish))return false;
  active=count;reset();ready=true;return true;
 }
 std::size_t latencyFrames()const noexcept{std::size_t n=main.latencyFrames();for(std::size_t i=0;i<active;++i)n+=sections[i].latencyFrames();return n;}
 void reset()noexcept{main.reset();for(auto& s:sections)s.reset();seen.fill(0);}
 bool process(float& l,float& r)noexcept{
  if(!ready||!main.process(l,r))return false;
  if(seen[0]<main.latencyFrames()){++seen[0];l=r=0;return true;}
  for(std::size_t i=0;i<active;++i){if(!sections[i].process(l,r))return false;if(seen[i+1]<sections[i].latencyFrames()){++seen[i+1];l=r=0;return true;}}
  return true;
 }
private:
 CausalRefinedVocalChain main;std::array<StagedWetSection,2> sections;std::array<std::size_t,3> seen{};std::size_t active=0;bool ready=false;
};
}
