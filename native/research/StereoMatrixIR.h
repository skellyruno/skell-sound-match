#pragma once
// Static stereo response model. Coefficients are prepared outside the audio
// callback. The four paths preserve L->L, R->L, L->R and R->R independently.
// No original plugin or host is used by this processor.
#include "PartitionedIR.h"
#include "TieredIR.h"
namespace skell::match {
template<class Kernel> class MatrixIRProcessor {
 Kernel ll,lr,rl,rr;
 bool ready=false;
public:
 bool prepare(const float* hLL,const float* hLR,const float* hRL,const float* hRR,std::size_t length) {
  ready=false;
  try {ll.prepare(hLL,length);lr.prepare(hLR,length);rl.prepare(hRL,length);rr.prepare(hRR,length);}
  catch(const std::invalid_argument&) {return false;}
  ready=true;return true;
 }
 void reset() noexcept {ll.reset();lr.reset();rl.reset();rr.reset();}
 bool process(float* left,float* right,std::size_t frames) noexcept {
  if(!ready||!left||!right||left==right)return false;
  for(std::size_t i=0;i<frames;++i){
   const float l=left[i],r=right[i];
   left[i]=ll.process(l)+lr.process(r);
   right[i]=rl.process(l)+rr.process(r);
  }
  return true;
 }
 static constexpr std::size_t additionalLatency=0;
};
template<std::size_t P=256> using StereoMatrixIR=MatrixIRProcessor<PartitionedIR<P>>;
using TieredStereoMatrixIR=MatrixIRProcessor<TieredIR>;
} // namespace skell::match

