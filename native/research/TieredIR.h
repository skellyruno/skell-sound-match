#pragma once
// Zero-added-latency nonuniform response processing. Early, middle and late
// coefficients use 256/1024/8192-sample partitions. Zero prefix taps preserve
// each tier's causal start while allowing its larger FFT to finish in time.
#include "PartitionedIR.h"
namespace skell::match {
class TieredIR {
 PartitionedIR<256> early;
 PartitionedIR<1024> middle;
 PartitionedIR<8192> late;
 bool hasMiddle=false,hasLate=false;
public:
 void prepare(const float* h,std::size_t length) {
  if(!h||!length||length>1048576)throw std::invalid_argument("invalid IR length");
  for(std::size_t i=0;i<length;++i)if(!std::isfinite(h[i]))throw std::invalid_argument("nonfinite IR");
  early.prepare(h,std::min<std::size_t>(length,1024));
  hasMiddle=length>1024;hasLate=length>8192;
  if(hasMiddle){
   std::vector<float> part(std::min<std::size_t>(length,8192),0.f);
   std::copy(h+1024,h+part.size(),part.begin()+1024);
   middle.prepare(part.data(),part.size());
  }
  if(hasLate){
   std::vector<float> part(length,0.f);
   std::copy(h+8192,h+length,part.begin()+8192);
   late.prepare(part.data(),part.size());
  }
 }
 void reset() noexcept {early.reset();middle.reset();late.reset();}
 float process(float x) noexcept {
  float y=early.process(x);
  if(hasMiddle)y+=middle.process(x);
  if(hasLate)y+=late.process(x);
  return y;
 }
 static constexpr std::size_t additionalLatency=0;
};
} // namespace skell::match

