#pragma once
// Static standalone adapter to the pinned Gridline Studio reverb research.
// GPL-3.0 upstream stays an external, verified dependency. No FL host/runtime.
#include "engine/FullReverbRef.h"
#include <memory>
namespace skell::match {
struct StudioReverbSettings {
 gl::fullrev::StudioKnobs knobs{};
 double bpm=140.;
 float wet=1.f;
};
class StudioReverbBridge {
 std::unique_ptr<gl::fullrev::StudioReverb> engine;
 StudioReverbSettings settings{};
 std::vector<float> dryL,dryR;
 bool ready=false;
public:
 bool prepare(int rate,std::size_t maxBlock,const StudioReverbSettings& s){
  ready=false;
  const auto& k=s.knobs;
  if(rate<32000||rate>192000||!maxBlock||maxBlock>8192||!std::isfinite(s.bpm)||s.bpm<10||s.bpm>522||!std::isfinite(s.wet)||s.wet<0||s.wet>1||
     k.lowCut<0||k.lowCut>3000||k.highCut<0||k.highCut>221||k.predelay<0||k.predelay>1536||k.room<1||k.room>100||k.diffusion<0||k.diffusion>100||k.decay<1||k.decay>200||k.damp<0||k.damp>221||k.bass<0||k.bass>300||k.cross<25||k.cross>2000||k.sep<-64||k.sep>64||k.dry<0||k.dry>160||k.er<0||k.er>256||k.wet<0||k.wet>256||k.modSpeed<0||k.modSpeed>1000||k.modDepth<0||k.modDepth>1000)return false;
  settings=s;engine=std::make_unique<gl::fullrev::StudioReverb>();engine->init(rate);
  dryL.assign(maxBlock,0.f);dryR=dryL;
  engine->process(settings.knobs,settings.bpm,dryL.data(),dryR.data(),0);
  ready=true;return true;
 }
 bool process(float* l,float* r,std::size_t n) noexcept {
  if(!ready||!l||!r||l==r)return false;
  for(std::size_t pos=0;pos<n;){
   const auto count=std::min(dryL.size(),n-pos);
   for(std::size_t j=0;j<count;++j){l[pos+j]=std::isfinite(l[pos+j])?l[pos+j]:0.f;r[pos+j]=std::isfinite(r[pos+j])?r[pos+j]:0.f;dryL[j]=l[pos+j];dryR[j]=r[pos+j];}
   engine->process(settings.knobs,settings.bpm,l+pos,r+pos,static_cast<int>(count));
   if(settings.wet!=1.f)for(std::size_t j=0;j<count;++j){l[pos+j]=dryL[j]+settings.wet*(l[pos+j]-dryL[j]);r[pos+j]=dryR[j]+settings.wet*(r[pos+j]-dryR[j]);}
   pos+=count;
  }
  return true;
 }
};
} // namespace skell::match

