#include "PeriodicWetTransfer.h"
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
int main(){using P=skell::match::PeriodicWetTransfer;P p;P::Tap t[2]{};t[0].lag=128;t[0].fixed[0]=1;t[0].sine[1]=.2;t[0].cosine[1]=.1;t[1].lag=500;t[1].fixed[0]=.2;assert(p.prepare(44100,128,.7,t,2));assert(p.latencyFrames()==128);std::array<float,10000> a{},b{};for(int pass=0;pass<2;++pass){forbidden=true;p.reset();for(int i=0;i<10000;++i){float l=i==0?.5f:0,r=l;assert(p.process(l,r));if(!pass){a[i]=l;b[i]=r;}else assert(a[i]==l&&b[i]==r);if(i==128){assert(std::abs(l-.55f)<1e-6&&std::abs(r-.45f)<1e-6);}else if(i==500){assert(std::abs(l-.1f)<1e-6&&std::abs(r-.1f)<1e-6);}else assert(l==0&&r==0);}forbidden=false;}
 assert(!p.prepare(48000,128,.7,t,2));assert(!p.prepare(44100,513,.7,t,2));assert(!p.prepare(44100,128,9,t,2));t[1].lag=128;assert(!p.prepare(44100,128,.7,t,2));t[1].lag=500;t[1].fixed[0]=std::numeric_limits<double>::quiet_NaN();assert(!p.prepare(44100,128,.7,t,2));t[1].fixed[0]=33;assert(!p.prepare(44100,128,.7,t,2));std::cout<<"periodic wet: latency, phase, reset, allocation, invalid-state passed\n";}
