#include "CausalVocalTransfer.h"
#include <cassert>
#include <cstdlib>
#include <new>
#include <limits>
#include <iostream>
static bool forbidAllocation=false;
void* operator new(std::size_t n){if(forbidAllocation)std::abort();if(auto* p=std::malloc(n?n:1))return p;throw std::bad_alloc();}
void* operator new[](std::size_t n){return ::operator new(n);}
void operator delete(void* p)noexcept{std::free(p);}
void operator delete[](void* p)noexcept{std::free(p);}
void operator delete(void* p,std::size_t)noexcept{std::free(p);}
void operator delete[](void* p,std::size_t)noexcept{std::free(p);}
int main(){using namespace skell::match;
 for(double sr:{32000.,44100.,48000.,96000.,192000.}){CausalPeakGuard p;assert(p.prepare(sr,0,-3,12));forbidAllocation=true;for(int i=0;i<10000;++i){float l=i==100?2.f:0.f,r=.5f*l;assert(p.process(l,r));assert(std::abs(l)<=std::pow(10.,-3./20.)+1e-7);assert(r==.5f*l);if(i<164)assert(l==0);if(i==164)assert(l>.69f);}p.reset();forbidAllocation=false;float x=std::numeric_limits<float>::quiet_NaN(),y=0;assert(!p.process(x,y));}
 CausalPeakGuard bad;assert(!bad.prepare(0,0,-3,12));assert(!bad.prepare(44100,25,-3,12));assert(!bad.prepare(44100,0,0,12));
 constexpr int N=256;std::array<float,4*N> h{};h[32]=1;h[N+32]=1;h[2*N+32]=1;h[3*N+32]=-1;CausalVocalTransfer v;assert(v.prepare(h.data(),N,0,32,44100,0,-3,12));assert(v.latencyFrames()==96);std::array<float,1024> out{};for(int pass=0;pass<2;++pass){forbidAllocation=true;v.reset();for(int i=0;i<1024;++i){float l=i==0?.25f:0.f,r=i==0?-.125f:0.f;assert(v.process(l,r));if(pass==0)out[i]=l;else assert(out[i]==l);if(i==96){assert(std::abs(l-.25f)<1e-6);assert(std::abs(r+.125f)<1e-6);}else assert(std::abs(l)<1e-6&&std::abs(r)<1e-6);}forbidAllocation=false;}
 assert(!v.prepare(h.data(),N,0,32,48000,0,-3,12));assert(!v.prepare(h.data(),N,0,N,44100,0,-3,12));h[0]=std::numeric_limits<float>::infinity();assert(!v.prepare(h.data(),N,0,32,44100,0,-3,12));h[0]=129;assert(!v.prepare(h.data(),N,0,32,44100,0,-3,12));
 // Exercise both nonlinear bases, all partitions and callback-safe reset.
 std::array<float,12*N> h2{};for(int kind:{1,2}){for(int j=0;j<(kind==1?6:12);++j){h2[j*N+8]=.1f;h2[j*N+180]=-.02f;}assert(v.prepare(h2.data(),N,kind,8,44100,0,-3,12));forbidAllocation=true;for(int i=0;i<10000;++i){float l=.2f*std::sin(i*.05f),r=.12f*std::cos(i*.04f);assert(v.process(l,r)&&std::isfinite(l)&&std::isfinite(r));}v.reset();forbidAllocation=false;}
 std::cout<<"causal transfer: latency, stereo, reset, peak, allocation and rejection checks passed\n";
}
