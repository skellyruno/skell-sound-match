#include "CausalVocalTransfer.h"
extern "C" int transfer(const float* in,float* out,int n,const float* kernel,int length,int kind,int lead,double rate,double gain,double ceiling,double release,int block){
 if(!in||!out||n<=0||length<=0||lead<0||block<=0)return 0;skell::match::CausalVocalTransfer g;if(!g.prepare(kernel,length,kind,lead,rate,gain,ceiling,release))return 0;const int L=g.latencyFrames();
 for(int start=0;start<n+L;start+=block)for(int i=start;i<std::min(n+L,start+block);++i){float l=i<n?in[2*i]:0,r=i<n?in[2*i+1]:0;if(!g.process(l,r))return 0;if(i>=L){out[2*(i-L)]=l;out[2*(i-L)+1]=r;}}
 return L;
}
