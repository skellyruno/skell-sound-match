#include "PeriodicWetVocalChain.h"
using namespace skell::match;
static bool cfg(const double* p,VocalRefinementSettings& s){if(!p||!std::isfinite(p[26])||(p[26]!=16&&p[26]!=32&&p[26]!=64))return false;std::copy_n(p,13,s.weights.begin());s.strength=p[13];s.attackMs=p[14];s.releaseMs=p[15];s.transient=p[16];s.threshold=p[17];s.midLowDb=p[18];s.midHighDb=p[19];s.sideLowDb=p[20];s.sideHighDb=p[21];s.crossoverHz=p[22];s.outputDb=p[23];s.ceilingDb=p[24];s.guardReleaseMs=p[25];s.lookahead=int(p[26]);return true;}
static bool recipe(const int* lags,const double* matrix,int count,PeriodicWetVocalChain::Echo::Recipe& r){if(!lags||!matrix||count<1||count>6)return false;r.rate=44100;r.count=count;for(int j=0;j<count;++j){r.lags[j]=lags[j];for(int k=0;k<4;++k)for(int c=0;c<2;++c)r.matrix[j*4+k][c]=matrix[j*8+k*2+c];}return true;}
extern "C" int sparse_echo(const float* in,float* out,int n,const int* lags,const double* matrix,int count){if(!in||!out||n<1||n>2147480000)return 0;PeriodicWetVocalChain::Echo::Recipe r;if(!recipe(lags,matrix,count,r))return 0;PeriodicWetVocalChain::Echo e;if(!e.prepare(44100,r))return 0;for(int i=0;i<n;++i){if(!std::isfinite(in[2*i])||!std::isfinite(in[2*i+1]))return 0;auto y=e.process(in[2*i],in[2*i+1]);if(!std::isfinite(y[0])||!std::isfinite(y[1]))return 0;out[2*i]=y[0];out[2*i+1]=y[1];}return 1;}
extern "C" int periodic_chain(const float* in,float* out,int n,const float* h,int len,int kind,int lead,const double* p,const int* lags,const double* coeff,int count,int wetLead,double freq,const double* wetCfg,const int* echoLags,const double* matrix,int echoCount,const double* tailCfg,int block){
 if(!in||!out||!h||!lags||!coeff||n<1||n>2147480000||len<1||lead<0||count<1||count>128||wetLead<0||wetLead>512||echoCount<0||echoCount>6||block<1||block>8192)return 0;
 VocalRefinementSettings a,b;if(!cfg(p,a)||!cfg(tailCfg,b))return 0;std::array<PeriodicWetTransfer::Tap,128> taps{};for(int j=0;j<count;++j){taps[j].lag=lags[j];for(int c=0;c<2;++c){taps[j].fixed[c]=coeff[j*2+c];taps[j].sine[c]=coeff[(count+j)*2+c];taps[j].cosine[c]=coeff[(2*count+j)*2+c];}}
 PeriodicWetVocalChain::Plan w;w.lead=wetLead;w.frequency=freq;w.taps=taps.data();w.count=count;if(!cfg(wetCfg,w.finish))return 0;PeriodicWetVocalChain::Echo::Recipe r;if(echoCount&&!recipe(echoLags,matrix,echoCount,r))return 0;PeriodicWetVocalChain chain;if(!chain.prepare(h,len,kind,lead,44100,a,w,echoCount?&r:nullptr,b))return 0;const int L=chain.latencyFrames();
 for(int start=0;start<n+L;start+=block){
  for(int i=start;i<std::min(n+L,start+block);++i){float l=i<n?in[2*i]:0,r0=i<n?in[2*i+1]:0;if(!chain.process(l,r0))return 0;if(i>=L){out[2*(i-L)]=l;out[2*(i-L)+1]=r0;}}
 }
 return L;
}
