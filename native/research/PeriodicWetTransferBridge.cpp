#include "PeriodicWetTransfer.h"
extern "C" int periodic(const float* input,float* output,int frames,const int* lags,const double* coeff,int count,int lead,double frequency,int block){
 if(!input||!output||!lags||!coeff||frames<1||frames>2147480000||count<1||count>128||lead<0||lead>512||block<1||block>8192)return 0;
 using P=skell::match::PeriodicWetTransfer;std::array<P::Tap,P::maxTaps> taps{};for(int j=0;j<count;++j){taps[j].lag=lags[j];for(int c=0;c<2;++c){taps[j].fixed[c]=coeff[j*2+c];taps[j].sine[c]=coeff[(count+j)*2+c];taps[j].cosine[c]=coeff[(2*count+j)*2+c];}}
 P p;if(!p.prepare(44100,lead,frequency,taps.data(),count))return 0;
 for(int start=0;start<frames+lead;start+=block)for(int i=start;i<std::min(frames+lead,start+block);++i){float l=i<frames?input[2*i]:0,r=i<frames?input[2*i+1]:0;if(!p.process(l,r))return 0;if(i>=lead){output[2*(i-lead)]=l;output[2*(i-lead)+1]=r;}}
 return 1;
}
