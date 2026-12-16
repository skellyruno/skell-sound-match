#include "ParallelWetVocalChain.h"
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
int main(){using namespace skell::match;constexpr int N=256,L=32;std::array<float,4*N> h{};h[L]=h[N+L]=h[2*N+L]=1;h[3*N+L]=-1;VocalRefinementSettings f;f.lookahead=16;PeriodicWetTransfer::Tap t;t.lag=L;t.fixed[0]=1;t.cosine[1]=.1;ParallelWetVocalChain::Plan w;w.lead=L;w.frequency=.7;w.taps=&t;w.count=1;w.finish=f;ParallelWetVocalChain c;ParallelWetVocalChain::Echo::Recipe e,d;e.count=2;e.lags[1]=44100;e.matrix[0][0]=e.matrix[1][1]=1;e.matrix[4][1]=.5;d.count=2;d.lags[1]=88200;d.matrix[0][0]=d.matrix[1][1]=.25;d.matrix[5][0]=.5;assert(c.prepare(h.data(),N,0,L,44100,f,w,&e,f,&d));const int lat=c.latencyFrames();assert(lat==112);
 for(int pass=0;pass<2;++pass){forbidden=true;c.reset();for(int i=0;i<lat+88200+100;++i){float l=i==0?.2f:0,r=l;assert(c.process(l,r));float x=i==lat?.27f:i==lat+88200?.1f:0,y=i==lat?.23f:i==lat+44100?.11f:0;assert(std::abs(l-x)<1e-6&&std::abs(r-y)<1e-6);}forbidden=false;}
 PeriodicWetVocalChain old;PeriodicWetVocalChain::Plan q;q.lead=w.lead;q.frequency=w.frequency;q.taps=w.taps;q.count=w.count;q.finish=w.finish;assert(old.prepare(h.data(),N,0,L,44100,f,q,&e,f));assert(c.prepare(h.data(),N,0,L,44100,f,w,&e,f));assert(c.latencyFrames()==old.latencyFrames());forbidden=true;for(int i=0;i<90000;++i){float l=.1f*std::sin(i*.013),r=.1f*std::cos(i*.023),a=l,b=r;assert(c.process(l,r)&&old.process(a,b));assert(l==a&&r==b);}forbidden=false;
 std::array<float,4*N> residual{};residual[10]=.25;residual[3*N+140]=-.5;assert(c.prepare(h.data(),N,0,L,44100,f,w,&e,f,nullptr,residual.data(),N));assert(c.latencyFrames()==std::size_t(lat));forbidden=true;for(int i=0;i<2000;++i){float l=i==0?.2f:0,r=l;assert(c.process(l,r));float a=i==lat?.22f:i==lat+10?.055f:0,b=i==lat?.18f:i==lat+140?-.09f:0;assert(std::abs(l-a)<1e-6&&std::abs(r-b)<1e-6);}forbidden=false;residual[0]=std::numeric_limits<float>::infinity();assert(!c.prepare(h.data(),N,0,L,44100,f,w,&e,f,nullptr,residual.data(),N));assert(!c.prepare(h.data(),N,0,L,44100,f,w,nullptr,f,&d));assert(!c.prepare(h.data(),N,0,L,48000,f,w,&e,f,&d));d.lags[1]=0;assert(!c.prepare(h.data(),N,0,L,44100,f,w,&e,f,&d));std::cout<<"parallel chain: alignment, 2s echo, reset, allocation, serial equivalence and invalid-plan checks passed\n";
}
