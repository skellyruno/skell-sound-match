#include "RecoveredLimiterBridge.h"
#if defined(_WIN32)
#define API extern "C" __declspec(dllexport)
#else
#define API extern "C" __attribute__((visibility("default")))
#endif
API int skell_limiter_latency(int rate,double attackMs){
 if(rate<32000||rate>192000||!std::isfinite(attackMs)||attackMs<0||attackMs>40)return -1;
 const float seconds=static_cast<float>(attackMs*.001);
 return seconds<.00011?0:static_cast<int>(static_cast<double>(seconds)*rate);
}
API int skell_limiter_take(float* l,float* r,int n,int rate,int block,const double* p){
 if(!l||!r||l==r||!p||n<1||n>3000000||block<1||block>8192)return 0;
 for(int i=0;i<8;++i)if(!std::isfinite(p[i]))return 0;
 if(p[6]!=std::floor(p[6])||p[7]!=std::floor(p[7])||p[6]<0||p[6]>7||p[7]<0||p[7]>7)return 0;
 try{
  skell::match::LimiterSettings s;s.inputDb=p[0];s.ceilingDb=p[1];s.attackMs=p[2];s.releaseMs=p[3];s.holdMs=p[4];s.saturationDb=p[5];s.attackCurve=static_cast<int>(p[6]);s.releaseCurve=static_cast<int>(p[7]);
  skell::match::RecoveredLimiterBridge engine;if(!engine.prepare(rate,s))return 0;
  for(int i=0;i<n;i+=block)if(!engine.process(l+i,r+i,std::min(block,n-i)))return 0;
  return 1;
 }catch(...){return 0;}
}
