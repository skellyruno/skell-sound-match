#include "EfficientWetVocalChain.h"
#include "ParallelWetVocalChain.h"
#include <cassert>
#include <cstdlib>
#include <new>
#include <limits>
#include <iostream>
static bool forbidden=false;
void* operator new(std::size_t n){if(forbidden)std::abort();if(auto*p=std::malloc(n?n:1))return p;throw std::bad_alloc();}
void* operator new[](std::size_t n){return ::operator new(n);}
void operator delete(void*p)noexcept{std::free(p);}void operator delete[](void*p)noexcept{std::free(p);}
void operator delete(void*p,std::size_t)noexcept{std::free(p);}void operator delete[](void*p,std::size_t)noexcept{std::free(p);}
int main(){using namespace skell::match;constexpr int N=256,L=32,T=16384;std::array<float,4*N> h{};h[L]=h[N+L]=h[2*N+L]=1;h[3*N+L]=-1;VocalRefinementSettings f;f.lookahead=16;PeriodicWetTransfer::Tap t;t.lag=L;t.fixed[0]=1;t.cosine[1]=.1;EfficientWetVocalChain::Plan w;w.lead=L;w.frequency=.7;w.taps=&t;w.count=1;w.finish=f;EfficientWetVocalChain c;EfficientWetVocalChain::Echo::Recipe e;e.count=2;e.lags[1]=44100;e.matrix[0][0]=e.matrix[1][1]=1;e.matrix[4][1]=.5;std::vector<float> residual(4*T);residual[10]=.25;residual[3*T+16383]=-.5;std::array<float,3> eq{1,.2f,-.1f};
 for(bool tiered:{false,true}){assert(c.prepare(h.data(),N,0,L,44100,f,w,&e,f,nullptr,residual.data(),T,eq.data(),eq.size(),tiered));assert(c.latencyFrames()==112);std::vector<std::array<float,2>> y(45000);for(int pass=0;pass<2;++pass){forbidden=true;c.reset();for(std::size_t i=0;i<y.size();++i){float l=i==0?.2f:0.f,r=l;assert(c.process(l,r));if(!pass)y[i]={l,r};else assert(y[i][0]==l&&y[i][1]==r);if(i==112){assert(std::abs(l-.22f)<1e-6&&std::abs(r-.18f)<1e-6);}if(i==113){assert(std::abs(l-.044f)<1e-6&&std::abs(r-.036f)<1e-6);}if(i==122)assert(std::abs(l-.055f)<1e-6);if(i==112+16383)assert(std::abs(r+.09f)<1e-6);if(i==112+44100)assert(std::abs(r-.11f)<1e-6);}forbidden=false;}}
 eq[0]=std::numeric_limits<float>::infinity();assert(!c.prepare(h.data(),N,0,L,44100,f,w,&e,f,nullptr,residual.data(),T,eq.data(),eq.size()));float l=.1f,r=.1f;assert(!c.process(l,r));assert(!c.prepare(h.data(),N,0,L,48000,f,w,&e,f));assert(!c.prepare(h.data(),N,0,L,44100,f,w,nullptr,f,nullptr,residual.data(),T));
 std::cout<<"efficient complete chain: EQ timing, long residual, echo, both FFT layouts, reset, allocation and invalid state passed\n";
}
