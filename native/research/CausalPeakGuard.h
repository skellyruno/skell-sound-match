#pragma once
#include <array>
#include <algorithm>
#include <cmath>
#include <cstddef>
namespace skell::match {
// Experimental fixed-latency linked sample-peak guard, not a true-peak limiter.
class CausalPeakGuard {
public:
 static constexpr std::size_t latency=64;
 bool prepare(double rate,double gainDb,double ceilingDb,double releaseMs) noexcept {
  ready=false;
  if(!std::isfinite(rate)||rate<32000||rate>192000||!std::isfinite(gainDb)||gainDb< -24||gainDb>24||!std::isfinite(ceilingDb)||ceilingDb< -12||ceilingDb> -1||!std::isfinite(releaseMs)||releaseMs<1||releaseMs>200)return false;
  inputGain=std::pow(10.,gainDb/20.);ceiling=std::pow(10.,ceilingDb/20.);release=std::exp(-1000./(rate*releaseMs));reset();ready=true;return true;
 }
 void reset() noexcept {ring.fill({0,0});peaks.fill(0);pos=0;gain=1;}
 bool process(float& l,float& r) noexcept {
  if(!ready||!std::isfinite(l)||!std::isfinite(r)||std::abs(l)>32||std::abs(r)>32)return false;
  const auto delayed=ring[pos];const double incomingL=l*inputGain,incomingR=r*inputGain;
  const double peak=std::max({*std::max_element(peaks.begin(),peaks.end()),std::abs(incomingL),std::abs(incomingR)});
  const double desired=peak>ceiling?ceiling/peak:1.;gain=desired<gain?desired:desired+release*(gain-desired);
  ring[pos]={incomingL,incomingR};peaks[pos]=std::max(std::abs(incomingL),std::abs(incomingR));pos=(pos+1)%latency;
  l=static_cast<float>(delayed[0]*gain);r=static_cast<float>(delayed[1]*gain);return true;
 }
private:
 std::array<std::array<double,2>,latency> ring{};std::array<double,latency> peaks{};std::size_t pos=0;double gain=1,inputGain=1,ceiling=1,release=0;bool ready=false;
};
}
