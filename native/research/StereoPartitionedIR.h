#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <complex>
#include <cstddef>
#include <stdexcept>
#include <vector>
namespace skell::match {
// Four-path causal convolution sharing the two input FFTs and two output IFFTs.
// SoA spectral products avoid std::complex special-case multiply overhead.
// prepare allocates; process/reset do not. Input layout [input][output][tap].
template<std::size_t P> class StereoPartitionedIR {
 static_assert(P>=16 && (P&(P-1))==0);
 using C=std::complex<float>;static constexpr std::size_t N=2*P,B=P+1;
 using Frame=std::array<C,N>;
 struct Spectrum {std::array<float,B> re{},im{};};
 std::array<std::array<float,P>,4> head{};
 std::array<std::array<float,2*P>,2> history{};
 std::array<std::array<float,P>,2> input{},tail{},overlap{};
 std::array<std::vector<Spectrum>,4> kernels;
 std::array<std::vector<Spectrum>,2> spectra;
 std::array<C,N/2> twiddle{};std::array<std::size_t,N> reverse{};Frame frame{};
 std::size_t pos=0,write=0,ring=0,ready=0,count=0,headCount=0,firstPartition=0;
 static C multiply(C a,C b)noexcept{return {a.real()*b.real()-a.imag()*b.imag(),a.real()*b.imag()+a.imag()*b.real()};}
 void fft(bool inverse) noexcept {
  for(std::size_t i=0;i<N;++i)if(i<reverse[i])std::swap(frame[i],frame[reverse[i]]);
  for(std::size_t len=2;len<=N;len*=2){const auto step=N/len;for(std::size_t j=0;j<len/2;++j){auto w=twiddle[j*step];if(inverse)w=std::conj(w);for(std::size_t i=j;i<N;i+=len){auto u=frame[i],v=multiply(frame[i+len/2],w);frame[i]=u+v;frame[i+len/2]=u-v;}}}
  if(inverse)for(auto& v:frame)v*=1.f/float(N);
 }
 void save(Spectrum& s)noexcept{for(std::size_t k=0;k<B;++k){s.re[k]=frame[k].real();s.im[k]=frame[k].imag();}}
 void finishBlock() noexcept {
  if(!count)return;
  for(int in=0;in<2;++in){for(std::size_t i=0;i<P;++i){frame[i]={input[in][i],0};frame[i+P]={};}fft(false);save(spectra[in][ring]);}
  ready=std::min(ready+1,count);
  for(int out=0;out<2;++out){Spectrum sum{};for(std::size_t j=firstPartition;j<ready;++j){const auto idx=ring>=j?ring-j:ring+count-j;for(int in=0;in<2;++in){const auto& x=spectra[in][idx];const auto& h=kernels[2*in+out][j];for(std::size_t k=0;k<B;++k){sum.re[k]+=x.re[k]*h.re[k]-x.im[k]*h.im[k];sum.im[k]+=x.re[k]*h.im[k]+x.im[k]*h.re[k];}}}
   frame[0]={sum.re[0],0};frame[P]={sum.re[P],0};for(std::size_t k=1;k<P;++k){frame[k]={sum.re[k],sum.im[k]};frame[N-k]=std::conj(frame[k]);}fft(true);
   for(std::size_t i=0;i<P;++i){tail[out][i]=frame[i].real()+overlap[out][i];overlap[out][i]=frame[i+P].real();}}
  if(++ring==count)ring=0;
 }
public:
 void prepare(const float* h,std::size_t length){
  if(!h||!length||length>16384)throw std::invalid_argument("invalid stereo IR length");
  for(std::size_t i=0;i<4*length;++i)if(!std::isfinite(h[i]))throw std::invalid_argument("nonfinite stereo IR");
  for(std::size_t k=0;k<N/2;++k){const double phase=-6.2831853071795864769*double(k)/double(N);twiddle[k]={float(std::cos(phase)),float(std::sin(phase))};}
  for(std::size_t i=0;i<N;++i){std::size_t q=i,r=0;for(std::size_t b=N;b>1;b>>=1){r=(r<<1)|(q&1);q>>=1;}reverse[i]=r;}
  headCount=0;for(int path=0;path<4;++path){head[path].fill(0);std::copy_n(h+path*length,std::min(P,length),head[path].begin());for(std::size_t i=0;i<std::min(P,length);++i)if(head[path][i]!=0)headCount=std::max(headCount,i+1);}
  count=length>P?(length-1)/P:0;firstPartition=count;
  for(auto& x:spectra)x.assign(count,{});
  for(int path=0;path<4;++path){kernels[path].assign(count,{});for(std::size_t j=0;j<count;++j){frame.fill({});const auto off=(j+1)*P;bool nonzero=false;for(std::size_t k=0;k<std::min(P,length-off);++k){const float v=h[path*length+off+k];frame[k]={v,0};nonzero|=v!=0;}if(nonzero){firstPartition=std::min(firstPartition,j);fft(false);save(kernels[path][j]);}}}
  reset();
 }
 void reset()noexcept{for(auto& a:history)a.fill(0);for(auto& a:input)a.fill(0);for(auto& a:tail)a.fill(0);for(auto& a:overlap)a.fill(0);pos=write=ring=ready=0;}
 std::array<float,2> process(float l,float r)noexcept{
  if(!std::isfinite(l))l=0;
  if(!std::isfinite(r))r=0;
  history[0][write]=history[0][write+P]=input[0][pos]=l;history[1][write]=history[1][write+P]=input[1][pos]=r;
  float ll=0,lr=0,rl=0,rr=0;for(std::size_t k=0;k<headCount;++k){const auto a=history[0][write+k],b=history[1][write+k];ll+=head[0][k]*a;lr+=head[1][k]*a;rl+=head[2][k]*b;rr+=head[3][k]*b;}
  std::array<float,2> y{ll+rl+tail[0][pos],lr+rr+tail[1][pos]};write=(write+P-1)&(P-1);if(++pos==P){pos=0;finishBlock();}return y;
 }
};
// Early 128-frame and optional 512-frame late partition. The exact zero
// prefix of the late tier preserves the original causal timing.
class StereoTieredIR {
 StereoPartitionedIR<128> early;StereoPartitionedIR<512> late;bool hasLate=false;
public:
 void prepare(const float* h,std::size_t n,bool tiered=true){if(!h||!n||n>16384)throw std::invalid_argument("invalid stereo tail");const auto cut=tiered?std::min<std::size_t>(1024,n):n;std::vector<float> a(4*cut);for(int p=0;p<4;++p)std::copy_n(h+p*n,cut,a.data()+p*cut);early.prepare(a.data(),cut);hasLate=n>cut;if(hasLate){std::vector<float> b(4*n,0);for(int p=0;p<4;++p)std::copy(h+p*n+cut,h+(p+1)*n,b.data()+p*n+cut);late.prepare(b.data(),n);}}
 void reset()noexcept{early.reset();if(hasLate)late.reset();}
 std::array<float,2> process(float l,float r)noexcept{auto y=early.process(l,r);if(hasLate){auto z=late.process(l,r);y[0]+=z[0];y[1]+=z[1];}return y;}
 static constexpr std::size_t additionalLatency=0;
};
}
