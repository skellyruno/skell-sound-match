#include "StagedWetTransfer.h"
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
int main(){using namespace skell::match;constexpr int N=256,L=32;std::array<float,4*N> h{};h[L]=1;h[3*N+L]=1;h[2*N+L+2]=.2f;
 for(int rate:{32000,44100,48000,96000,192000}){StagedWetTransfer w;StagedWetTransfer::Echo::Recipe r;r.rate=rate;r.count=2;r.lags[1]=rate*2;r.matrix[0][0]=1;r.matrix[1][1]=1;r.matrix[4][1]=.5;r.matrix[5][0]=-.25;assert(w.prepare(h.data(),N,L,rate,r));assert(w.latencyFrames()==L);
 forbid=true;for(int pass=0;pass<2;++pass){w.reset();for(int i=0;i<2*rate+L+10;++i){float a=i==0?.5f:0,b=i==0?.25f:0;assert(w.process(a,b));float x=i==L?.5f:i==L+2?.05f:i==2*rate+L?-.0625f:0;float y=i==L?.25f:i==2*rate+L?.25f:i==2*rate+L+2?.025f:0;assert(std::abs(a-x)<1e-6f&&std::abs(b-y)<1e-6f);}}forbid=false;
 float a=std::numeric_limits<float>::quiet_NaN(),b=0;assert(!w.process(a,b));assert(!w.prepare(h.data(),N,L,rate==44100?48000:44100,r));assert(!w.prepare(h.data(),N,N,rate,r));r.lags[1]=0;assert(!w.prepare(h.data(),N,L,rate,r));r.lags[1]=2*rate;r.matrix[0][0]=9;assert(!w.prepare(h.data(),N,L,rate,r));r.matrix[0][0]=1;h[0]=std::numeric_limits<float>::infinity();assert(!w.prepare(h.data(),N,L,rate,r));h[0]=0;}
 std::cout<<"5-rate stereo/long-echo latency, reset, allocation and invalid-state checks passed\n";
}
