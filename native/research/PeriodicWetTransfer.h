#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <cstddef>
namespace skell::match {
// Research-only periodic mid-to-stereo FIR. No target audio, allocation,
// or coefficient fitting on the callback. Reset uses a frozen phase origin.
// A new performance may start at a different modulation phase.
class PeriodicWetTransfer {
public:
 static constexpr std::size_t maxTaps=128,capacity=2048;
 struct Tap {int lag=0;std::array<double,2> fixed{},sine{},cosine{};};
 bool prepare(int rate,int lead,double frequency,const Tap* taps,std::size_t count) noexcept {
  ready=false;if(rate!=44100||lead<0||lead>512||!std::isfinite(frequency)||frequency<0||frequency>8||!taps||count<1||count>maxTaps)return false;
  double bound[2]{};int last=-1;for(std::size_t j=0;j<count;++j){const auto& t=taps[j];if(t.lag<=last||t.lag>=int(capacity))return false;last=t.lag;for(int c=0;c<2;++c){for(double a:{t.fixed[c],t.sine[c],t.cosine[c]}){if(!std::isfinite(a))return false;bound[c]+=std::abs(a);}}}if(bound[0]+bound[1]>32)return false;
  std::copy_n(taps,count,kernel.begin());size=count;lat=lead;omega=6.2831853071795864769*frequency/rate;stepSin=std::sin(omega);stepCos=std::cos(omega);reset();ready=true;return true;
 }
 void reset()noexcept{history.fill(0);pos=0;clock=0;phaseSin=std::sin(-omega*lat);phaseCos=std::cos(-omega*lat);}
 int latencyFrames()const noexcept{return lat;}
 bool process(float& l,float& r)noexcept{
  if(!ready||!std::isfinite(l)||!std::isfinite(r)||std::max(std::abs(l),std::abs(r))>6)return false;
  history[pos]=(l+r)*.5f;double m=0,s=0;for(std::size_t j=0;j<size;++j){const auto& t=kernel[j];const double x=history[(pos+capacity-std::size_t(t.lag))&(capacity-1)];m+=x*(t.fixed[0]+t.sine[0]*phaseSin+t.cosine[0]*phaseCos);s+=x*(t.fixed[1]+t.sine[1]*phaseSin+t.cosine[1]*phaseCos);}
  pos=(pos+1)&(capacity-1);const double nextSin=phaseSin*stepCos+phaseCos*stepSin;phaseCos=phaseCos*stepCos-phaseSin*stepSin;phaseSin=nextSin;if((++clock&4095u)==0){const double a=std::hypot(phaseSin,phaseCos);phaseSin/=a;phaseCos/=a;}
  l=float(m+s);r=float(m-s);return std::isfinite(l)&&std::isfinite(r);
 }
private:
 std::array<Tap,maxTaps> kernel{};std::array<float,capacity> history{};std::size_t size=0,pos=0,clock=0;int lat=0;double omega=0,stepSin=0,stepCos=1,phaseSin=0,phaseCos=1;bool ready=false;
};
}
