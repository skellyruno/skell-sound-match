#include "PeriodicWetVocalChain.h"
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
int main(){using namespace skell::match;constexpr int N=256,L=32;std::array<float,4*N> h{};h[L]=h[N+L]=h[2*N+L]=1;h[3*N+L]=-1;VocalRefinementSettings f;f.lookahead=16;PeriodicWetTransfer::Tap t;t.lag=L;t.fixed[0]=1;t.cosine[1]=.1;PeriodicWetVocalChain::Plan w;w.lead=L;w.frequency=.7;w.taps=&t;w.count=1;w.finish=f;PeriodicWetVocalChain c;PeriodicWetVocalChain::Echo::Recipe e;e.count=2;e.lags[1]=44100;e.matrix[0][0]=e.matrix[1][1]=1;e.matrix[4][1]=.5;assert(c.prepare(h.data(),N,0,L,44100,f,w,&e,f));assert(c.latencyFrames()==112);const int lat=c.latencyFrames();
 for(int pass=0;pass<2;++pass){forbidden=true;c.reset();for(int i=0;i<lat+44100+100;++i){float l=i==0?.5f:0,r=l;assert(c.process(l,r));float x=i==lat?.55f:0,y=i==lat?.45f:i==lat+44100?.275f:0;assert(std::abs(l-x)<1e-6&&std::abs(r-y)<1e-6);}forbidden=false;}
 assert(c.prepare(h.data(),N,0,L,44100,f,w,nullptr,f));assert(c.latencyFrames()==96);float a=std::numeric_limits<float>::quiet_NaN(),b=0;assert(!c.process(a,b));assert(!c.prepare(h.data(),N,0,L,48000,f,w,&e,f));w.count=0;assert(!c.prepare(h.data(),N,0,L,44100,f,w,&e,f));std::cout<<"periodic chain: phase, exact latency, 1s echo, reset, allocation, invalid-state passed\n";}
