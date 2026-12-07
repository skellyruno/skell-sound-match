#include "StagedWetVocalChain.h"
#include <cassert>
#include <cstdlib>
#include <new>
#include <limits>
#include <iostream>
static bool forbid=false;
void* operator new(std::size_t n){if(forbid)std::abort();if(auto*p=std::malloc(n?n:1))return p;throw std::bad_alloc();}
void* operator new[](std::size_t n){return ::operator new(n);}
void operator delete(void*p)noexcept{std::free(p);}void operator delete[](void*p)noexcept{std::free(p);}
void operator delete(void*p,std::size_t)noexcept{std::free(p);}void operator delete[](void*p,std::size_t)noexcept{std::free(p);}
int main(){using namespace skell::match;constexpr int N=256,L=32;std::array<float,4*N> h{},w{};h[L]=h[N+L]=h[2*N+L]=1;h[3*N+L]=-1;w[L]=w[3*N+L]=1;
 VocalRefinementSettings f;f.lookahead=16;StagedWetVocalChain c;StagedWetVocalChain::WetPlan a[2];for(auto& p:a){p.kernel=w.data();p.length=N;p.lead=L;p.echo.rate=44100;p.echo.count=1;p.echo.matrix[0][0]=p.echo.matrix[1][1]=1;p.finish=f;}
 a[1].echo.count=2;a[1].echo.lags[1]=44100;a[1].echo.matrix[4][1]=.5;assert(c.prepare(h.data(),N,0,L,44100,f,a,2));const int lat=c.latencyFrames();assert(lat==144);
 forbid=true;for(int pass=0;pass<2;++pass){c.reset();for(int i=0;i<44100+lat+100;++i){float l=i==0?.25f:0,r=i==0?-.125f:0;assert(c.process(l,r));float x=i==lat?.25f:0,y=i==lat?-.125f:i==44100+lat?.125f:0;assert(std::abs(l-x)<1e-6f&&std::abs(r-y)<1e-6f);}}forbid=false;
 float l=std::numeric_limits<float>::quiet_NaN(),r=0;assert(!c.process(l,r));assert(!c.prepare(h.data(),N,0,L,44100,f,a,3));assert(!c.prepare(h.data(),N,0,L,48000,f,a,2));assert(!c.prepare(h.data(),N,0,L,44100,f,nullptr,1));
 std::cout<<"full three-stage chain: startup, exact latency, echo, reset, allocation and invalid-plan tests passed\n";
}
