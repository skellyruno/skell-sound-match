#include "StagedWetVocalChain.h"
using namespace skell::match;
static bool cfg(const double* p,VocalRefinementSettings& s){if(!p||!std::isfinite(p[26])||(p[26]!=16&&p[26]!=32&&p[26]!=64))return false;std::copy_n(p,13,s.weights.begin());s.strength=p[13];s.attackMs=p[14];s.releaseMs=p[15];s.transient=p[16];s.threshold=p[17];s.midLowDb=p[18];s.midHighDb=p[19];s.sideLowDb=p[20];s.sideHighDb=p[21];s.crossoverHz=p[22];s.outputDb=p[23];s.ceilingDb=p[24];s.guardReleaseMs=p[25];s.lookahead=int(p[26]);return true;}
struct WetArgs {const float* h;int len,lead;const int* lags;int count;const double* matrix;const double* p;};
extern "C" int chain(const float* in,float* out,int n,const float* h,int len,int kind,int lead,const double* p,const WetArgs* args,int count,int block){
 if(!in||!out||!h||n<1||n>2147480000||len<1||lead<0||count<0||count>2||(count&&!args)||block<1||block>8192)return 0;
 VocalRefinementSettings s;if(!cfg(p,s))return 0;std::array<StagedWetVocalChain::WetPlan,2> plans{};
 for(int i=0;i<count;++i){auto& a=args[i];auto& w=plans[i];if(!a.h||a.len<1||a.lead<0||!a.lags||!a.matrix||a.count<1||a.count>6||!cfg(a.p,w.finish))return 0;w.kernel=a.h;w.length=a.len;w.lead=a.lead;w.echo.rate=44100;w.echo.count=a.count;for(int j=0;j<a.count;++j){w.echo.lags[j]=a.lags[j];for(int k=0;k<4;++k)for(int c=0;c<2;++c)w.echo.matrix[j*4+k][c]=a.matrix[j*8+k*2+c];}}
 StagedWetVocalChain c;if(!c.prepare(h,len,kind,lead,44100,s,plans.data(),count))return 0;const int L=c.latencyFrames();
 for(int start=0;start<n+L;start+=block)for(int i=start;i<std::min(n+L,start+block);++i){float l=i<n?in[2*i]:0,r=i<n?in[2*i+1]:0;if(!c.process(l,r))return 0;if(i>=L){out[2*(i-L)]=l;out[2*(i-L)+1]=r;}}
 return L;
}
