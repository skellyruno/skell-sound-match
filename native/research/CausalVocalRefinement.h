#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
namespace skell::match {
// Research-only linked envelope correction. Features are measured on aligned
// original dry and unguarded native transfer output, never the target at runtime.
struct VocalRefinementSettings {
 std::array<double,13> weights{};
 double strength=0,attackMs=4,releaseMs=30,transient=0,threshold=.1;
 double midLowDb=0,midHighDb=0,sideLowDb=0,sideHighDb=0,crossoverHz=1800;
 double outputDb=0,ceilingDb=-4,guardReleaseMs=8;
 int lookahead=32;
};
class CausalVocalRefinement {
public:
 bool prepare(double rate,const VocalRefinementSettings& s) noexcept {
  ready=false;auto bounded=[](double v,double lo,double hi){return std::isfinite(v)&&v>=lo&&v<=hi;};
  if(!bounded(rate,32000,192000)||!bounded(s.strength,0,1)||!bounded(s.attackMs,1,100)||!bounded(s.releaseMs,1,200)||!bounded(s.transient,-.5,.5)||!bounded(s.threshold,.0001,4)||!bounded(s.outputDb,-24,24)||!bounded(s.ceilingDb,-12,-1)||!bounded(s.guardReleaseMs,1,200)||!bounded(s.crossoverHz,200,8000)||(s.lookahead!=16&&s.lookahead!=32&&s.lookahead!=64))return false;
  for(double w:s.weights)if(!bounded(w,-30,30))return false;
  const std::array<double,4> bands{s.midLowDb,s.midHighDb,s.sideLowDb,s.sideHighDb};for(std::size_t i=0;i<4;++i){if(!bounded(bands[i],-12,12))return false;bandGain[i]=std::pow(10.,bands[i]/20.);}
  cfg=s;constexpr double ms[]{3,25,100,400};for(int i=0;i<4;++i)coef[i]=-std::expm1(-1000./(rate*ms[i]));
  attack=-std::expm1(-1000./(rate*s.attackMs));release=-std::expm1(-1000./(rate*s.releaseMs));pole=-std::expm1(-6.283185307179586*s.crossoverHz/rate);guardRelease=std::exp(-1000./(rate*s.guardReleaseMs));outGain=std::pow(10.,s.outputDb/20.);ceiling=std::pow(10.,s.ceilingDb/20.);reset();ready=true;return true;
 }
 void reset()noexcept{for(auto& a:power)a.fill(0);split.fill(0);ring.fill({0,0});peaks.fill(0);pos=0;gainDb=0;guardGain=1;}
 int latencyFrames()const noexcept{return cfg.lookahead;}
 bool shape(float dl,float dr,float& l,float& r)noexcept {
  if(!ready||!std::isfinite(dl)||!std::isfinite(dr)||!std::isfinite(l)||!std::isfinite(r)||std::max({std::abs(dl),std::abs(dr),std::abs(l),std::abs(r)})>32.f)return false;
  if(cfg.strength>0){std::array<double,13> f{};f[0]=1;const double p[2]{(double(dl)*dl+double(dr)*dr)*.5,(double(l)*l+double(r)*r)*.5};for(int ch=0;ch<2;++ch){std::array<double,4> e{};for(int i=0;i<4;++i){power[ch][i]+=coef[i]*(p[ch]-power[ch][i]);e[i]=10*std::log10(std::max(power[ch][i],1.e-12));}const int j=1+ch*5;f[j]=std::clamp((e[1]+30)/20,-4.,3.);f[j+1]=std::clamp((e[0]-e[1])/12,-3.,3.);f[j+2]=std::clamp((e[1]-e[2])/12,-3.,3.);f[j+3]=std::clamp((e[2]-e[3])/12,-3.,3.);f[j+4]=std::clamp((e[1]+50)/15,-4.,0.);}f[11]=f[1]*f[1];f[12]=f[6]*f[6];double g=0;for(int i=0;i<13;++i)g+=cfg.weights[i]*f[i];g=std::clamp(g*cfg.strength,-12.,12.);gainDb+=(g<gainDb?attack:release)*(g-gainDb);const double gain=std::pow(10.,gainDb/20.);l=float(l*gain);r=float(r*gain);}
  if(cfg.midLowDb!=0||cfg.midHighDb!=0||cfg.sideLowDb!=0||cfg.sideHighDb!=0){const double m=(double(l)+r)*.5,s=(double(l)-r)*.5;split[0]+=pole*(m-split[0]);split[1]+=pole*(s-split[1]);const double a=split[0]*bandGain[0]+(m-split[0])*bandGain[1],b=split[1]*bandGain[2]+(s-split[1])*bandGain[3];l=float(a+b);r=float(a-b);}
  if(cfg.transient!=0){const double p=std::max(std::abs(l),std::abs(r));const double g=std::clamp(1+cfg.transient*std::max(p/cfg.threshold-1.,0.),.5,1.8);l=float(l*g);r=float(r*g);}
  return std::isfinite(l)&&std::isfinite(r);
 }
 bool guard(float& l,float& r)noexcept {
  if(!ready||!std::isfinite(l)||!std::isfinite(r)||std::max(std::abs(l),std::abs(r))>32.f)return false;
  const auto delayed=ring[pos];const double a=l*outGain,b=r*outGain;const double peak=std::max({*std::max_element(peaks.begin(),peaks.begin()+cfg.lookahead),std::abs(a),std::abs(b)});const double desired=peak>ceiling?ceiling/peak:1.;guardGain=desired<guardGain?desired:desired+guardRelease*(guardGain-desired);ring[pos]={a,b};peaks[pos]=std::max(std::abs(a),std::abs(b));if(++pos==cfg.lookahead)pos=0;l=float(delayed[0]*guardGain);r=float(delayed[1]*guardGain);return true;
 }
 bool process(float dl,float dr,float& l,float& r)noexcept{return shape(dl,dr,l,r)&&guard(l,r);}
private:
 VocalRefinementSettings cfg;std::array<std::array<double,4>,2> power{};std::array<double,4> coef{},bandGain{};std::array<double,2> split{};std::array<std::array<double,2>,64> ring{};std::array<double,64> peaks{};int pos=0;double gainDb=0,guardGain=1,attack=0,release=0,pole=0,outGain=1,ceiling=1,guardRelease=0;bool ready=false;
};
}
