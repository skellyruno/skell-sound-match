#include "CausalRefinedVocalChain.h"
#include <cassert>
#include <cstdlib>
#include <new>
#include <limits>
#include <iostream>
static bool forbidden=false;
void* operator new(std::size_t n){if(forbidden)std::abort();if(auto* p=std::malloc(n?n:1))return p;throw std::bad_alloc();}
void* operator new[](std::size_t n){return ::operator new(n);}
void operator delete(void* p)noexcept{std::free(p);}
void operator delete[](void* p)noexcept{std::free(p);}
void operator delete(void* p,std::size_t)noexcept{std::free(p);}
void operator delete[](void* p,std::size_t)noexcept{std::free(p);}
int main(){using namespace skell::match;
 for(double sr:{32000.,44100.,48000.,96000.,192000.})for(int la:{16,32,64}){VocalRefinementSettings s;s.lookahead=la;s.ceilingDb=-3;CausalVocalRefinement f;assert(f.prepare(sr,s));assert(f.latencyFrames()==la);forbidden=true;for(int i=0;i<10000;++i){float l=i==100?2.f:0.f,r=.5f*l;assert(f.process(l,r,l,r));assert(std::abs(l)<=std::pow(10.,-3./20.)+1e-7);assert(r==.5f*l);if(i<100+la)assert(l==0);if(i==100+la)assert(l>.69f);}f.reset();forbidden=false;}
 constexpr int N=256,lead=128;std::array<float,4*N> h{};h[lead]=1;h[N+lead]=1;h[2*N+lead]=1;h[3*N+lead]=-1;VocalRefinementSettings s;s.lookahead=16;CausalRefinedVocalChain c;assert(c.prepare(h.data(),N,0,lead,44100,s));assert(c.latencyFrames()==144);forbidden=true;for(int i=0;i<2000;++i){float l=i==0?.25f:0.f,r=i==0?-.125f:0.f;assert(c.process(l,r));if(i==144){assert(std::abs(l-.25f)<1e-6);assert(std::abs(r+.125f)<1e-6);}else assert(std::abs(l)<1e-6&&std::abs(r)<1e-6);}c.reset();forbidden=false;
 // Nonzero envelope, stereo and transient stages; reset must be exact.
 s.weights[1]=2;s.weights[6]=-3;s.strength=.7;s.transient=.2;s.midLowDb=-2;s.sideHighDb=4;assert(c.prepare(h.data(),N,0,lead,44100,s));std::array<float,8000> left{},right{};for(int pass=0;pass<2;++pass){forbidden=true;c.reset();for(std::size_t i=0;i<left.size();++i){float l=.2f*std::sin(i*.05),r=.1f*std::cos(i*.12);assert(c.process(l,r)&&std::isfinite(l)&&std::isfinite(r));if(pass==0){left[i]=l;right[i]=r;}else{assert(l==left[i]&&r==right[i]);}assert(std::max(std::abs(l),std::abs(r))<=std::pow(10.,s.ceilingDb/20.)+1e-7);}forbidden=false;}
 float a=std::numeric_limits<float>::quiet_NaN(),b=0;assert(!c.process(a,b));assert(!c.prepare(h.data(),N,0,lead,48000,s));CausalVocalRefinement f;s.lookahead=0;assert(!f.prepare(44100,s));s.lookahead=32;s.weights[0]=std::numeric_limits<double>::infinity();assert(!f.prepare(44100,s));s.weights[0]=0;s.sideLowDb=13;assert(!f.prepare(44100,s));
 // A 16,384-tap wet kernel includes its declared lead. Reject the next tap.
 std::vector<float> wet(4*(16384+lead));wet[lead]=1;wet[16384+lead+lead]=1;VocalRefinementSettings good;assert(c.prepare(wet.data(),16384+lead,0,lead,44100,good));assert(!c.prepare(wet.data(),16385+lead,0,lead,44100,good));
 std::cout<<"refined native chain: latency, linked peak, stereo, reset, allocation, invalid-state tests passed\n";
}
