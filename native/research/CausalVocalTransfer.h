#pragma once
#include "PartitionedIR.h"
#include "CausalPeakGuard.h"
namespace skell::match {
// Research-only frozen dynamic FIR; kernel length/lead are explicitly bounded.
// Coefficients are prepared off the callback. Host must report latencyFrames().
// Only calibrated rate is accepted: resampling a nonlinear model is not parity.
class CausalVocalTransfer {
public:
 bool prepare(const float* kernel,std::size_t length,int kind,std::size_t lead,double rate,double gain,double ceiling,double release) {
  ready=false;if(!kernel||length<1||lead>512||lead>=length||length>16384+lead||kind<0||kind>2||rate!=44100.)return false;
  count=kind==0?2:kind==1?3:6;featureKind=kind;lat=lead+CausalPeakGuard::latency;
  if(!guard.prepare(rate,gain,ceiling,release))return false;
  // Input layout [feature][channel][tap]. Bound the complete linear gain.
  double sum[2]{};for(int j=0;j<count;++j)for(int c=0;c<2;++c)for(std::size_t i=0;i<length;++i){const auto v=kernel[(j*2+c)*length+i];if(!std::isfinite(v))return false;sum[c]+=std::abs(v);}
  if(std::max(sum[0],sum[1])>128)return false;
  try{for(int j=0;j<count;++j)for(int c=0;c<2;++c)filters[j*2+c].prepare(kernel+(j*2+c)*length,length);}catch(const std::exception&){return false;}
  constexpr double ms[]{3,90,85,350};for(int i=0;i<4;++i)coef[i]=-std::expm1(-1000./(rate*ms[i]));reset();ready=true;return true;
 }
 std::size_t latencyFrames()const noexcept{return lat;}
 void reset()noexcept{for(auto& f:filters)f.reset();e.fill(0);guard.reset();}
 std::size_t rawLatencyFrames()const noexcept{return lat>=CausalPeakGuard::latency?lat-CausalPeakGuard::latency:0;}
 bool processRaw(float& l,float& r)noexcept{
  if(!ready||!std::isfinite(l)||!std::isfinite(r)||std::abs(l)>6||std::abs(r)>6)return false;
  const float m=(l+r)*.5f;std::array<float,6> b{};b[0]=m;
  if(featureKind==0)b[1]=(l-r)*.5f;
  else {const double power=(double(l)*l+double(r)*r)*.5;for(int i=0;i<4;++i)e[i]+=coef[i]*(power-e[i]);auto amp=[&](int i){return std::sqrt(std::max(e[i],1.e-12));};const double g=std::clamp(std::max(amp(0),amp(1))/.063,.03,30.);b[1]=float(m*(std::clamp(std::pow(g,-.5),.2,4.)-1));b[2]=float(m*(std::clamp(std::pow(g,-.85),.1,6.)-1));if(featureKind==2){b[3]=float(m*(std::clamp(amp(0)/(amp(2)+1.e-6),.2,4.)-1));b[4]=float(m*(std::clamp(amp(2)/(amp(3)+1.e-6),.2,4.)-1));b[5]=m*std::abs(m)/(.08f+std::abs(m));}}
  float a=0,z=0;for(int j=0;j<count;++j){a+=filters[j*2].process(b[j]);z+=filters[j*2+1].process(b[j]);}l=a;r=z;return std::isfinite(l)&&std::isfinite(r);
 }
 bool process(float& l,float& r)noexcept{return processRaw(l,r)&&guard.process(l,r);}
private:
 std::array<PartitionedIR<128>,12> filters;CausalPeakGuard guard;std::array<double,4> e{},coef{};std::size_t lat=0;int count=0,featureKind=0;bool ready=false;
};
}
