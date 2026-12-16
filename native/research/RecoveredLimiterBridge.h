#pragma once
// Optional static adapter to pinned external GPL-3.0 Gridline research.
// Generated dependency is private/build-only. No original plugin/FL runtime.
#include "RecoveredLimiterK2.h"
namespace skell::match {
struct LimiterSettings {
 double inputDb=0,ceilingDb=0,attackMs=2,releaseMs=85.5,holdMs=10,saturationDb=0;
 int attackCurve=2,releaseCurve=2;
};
class RecoveredLimiterBridge {
 skell_limiter_dependency::PluginState state;skell_limiter_dependency::ProcessContext context;
 std::unique_ptr<skell_limiter_dependency::LimiterK2> engine;
 bool ready=false;
public:
 bool prepare(int rate,const LimiterSettings& s){
  ready=false;
  const auto in=[](double x,double a,double b){return std::isfinite(x)&&x>=a&&x<=b;};
  if(rate<32000||rate>192000||!in(s.inputDb,-24,24)||!in(s.ceilingDb,-24,6)||!in(s.attackMs,0,40)||!in(s.releaseMs,0,4000)||!in(s.holdMs,0,500)||!in(s.saturationDb,-48,0)||s.attackCurve<0||s.attackCurve>7||s.releaseCurve<0||s.releaseCurve>7|| (s.saturationDb<-.001&&s.saturationDb>std::min(s.ceilingDb,0.)))return false;
  state.params.assign(skell_limiter_dependency::pp::Count,0.f);context.sampleRate=rate;
  const auto set=[&](int i,double v){state.params[static_cast<std::size_t>(i)]=static_cast<float>(v);};
  using namespace skell_limiter_dependency::pp;
  set(LimGain,s.inputDb);set(LimCeiling,s.ceilingDb);set(LimAttack,s.attackMs*.001);set(LimRelease,s.releaseMs*.001);set(LimReleaseW,s.releaseMs*.001);set(LimHold,s.holdMs*.001);
  set(LimAtkCurve,s.attackCurve);set(LimRelCurve,s.releaseCurve);set(LimCompThresh,0);set(LimCompRatio,1);set(LimCompRms,.001);set(LimCompAttack,.0001);set(LimCompRelease,.248);set(LimCompReleaseW,.248);
  set(LimGateThresh,-80);set(LimGateFloor,-80);set(LimGateRelease,.05);set(LimGateReleaseW,.05);set(LimSaturation,s.saturationDb);
  engine=std::make_unique<skell_limiter_dependency::LimiterK2>();engine->reset();ready=true;return true;
 }
 int latency()const noexcept{return ready?engine->latencyFor(state,context.sampleRate):0;}
 void reset()noexcept{if(ready)engine->reset();}
 bool process(float* l,float* r,int n)noexcept{
  if(!ready||!l||!r||l==r||n<0)return false;
  for(int i=0;i<n;++i)if(!std::isfinite(l[i])||!std::isfinite(r[i]))return false;
  engine->process(state,context,l,r,n);return true;
 }
};
}
