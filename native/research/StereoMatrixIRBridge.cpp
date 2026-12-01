#include "StereoMatrixIR.h"
#include <memory>
#if defined(_WIN32)
#define SKELL_EXPORT __declspec(dllexport)
#else
#define SKELL_EXPORT __attribute__((visibility("default")))
#endif
// Offline take entry point for validation. Stateful sample processing is in
// StereoMatrixIR and can be embedded directly in a native rack.
extern "C" SKELL_EXPORT int skell_matrix_ir_take(float* left,float* right,int frames,
 const float* kernels,int taps,int block) noexcept {
 if(!left||!right||left==right||!kernels||frames<1||taps<1||taps>1048576||block<1||block>8192)return 0;
 try {
  auto processor=std::make_unique<skell::match::TieredStereoMatrixIR>();
  if(!processor->prepare(kernels,kernels+taps,kernels+2*taps,kernels+3*taps,static_cast<std::size_t>(taps)))return 0;
  for(int i=0;i<frames;){
   const int n=std::min(block,frames-i);
   if(!processor->process(left+i,right+i,static_cast<std::size_t>(n)))return 0;
   i+=n;
  }
  return 1;
 } catch(...) {return 0;}
}

