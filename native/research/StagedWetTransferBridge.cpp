#include "StagedWetTransfer.h"
extern "C" int wet(const float* in,float* out,int n,const float* h,int len,int lead,int rate,const int* lags,int count,const double* mat,int block){
 if(!in||!out||!h||!lags||!mat||n<1||n>2147480000||len<1||lead<0||count<1||count>6||block<1||block>8192)return 0;
 skell::match::StagedWetTransfer::Echo::Recipe r;r.rate=rate;r.count=count;
 for(int i=0;i<count;++i){r.lags[i]=lags[i];for(int j=0;j<4;++j)for(int k=0;k<2;++k)r.matrix[i*4+j][k]=mat[i*8+j*2+k];}
 skell::match::StagedWetTransfer stage;if(!stage.prepare(h,len,lead,rate,r))return 0;
 for(int start=0;start<n+lead;start+=block)for(int i=start;i<std::min(n+lead,start+block);++i){float l=i<n?in[2*i]:0,r0=i<n?in[2*i+1]:0;if(!stage.process(l,r0))return 0;if(i>=lead){out[2*(i-lead)]=l;out[2*(i-lead)+1]=r0;}}
 return 1;
}
