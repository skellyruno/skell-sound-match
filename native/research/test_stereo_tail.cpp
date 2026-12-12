#include "StereoPartitionedIR.h"
#include "PartitionedIR.h"
#include <cassert>
#include <cstdio>
#include <cstdlib>
#include <new>
#include <limits>
static bool forbid=false;
void* operator new(std::size_t n){if(forbid)std::abort();if(auto*p=std::malloc(n?n:1))return p;throw std::bad_alloc();}
void* operator new[](std::size_t n){return ::operator new(n);}
void operator delete(void*p)noexcept{std::free(p);}void operator delete[](void*p)noexcept{std::free(p);}
void operator delete(void*p,std::size_t)noexcept{std::free(p);}void operator delete[](void*p,std::size_t)noexcept{std::free(p);}
int main(){using namespace skell::match;float worst=0;for(bool tiered:{false,true})for(std::size_t n:{1,128,129,1024,1025,16384}){std::vector<float> h(4*n);for(std::size_t i=0;i<h.size();++i)h[i]=.01f*std::sin(i*.127)*std::exp(-double(i%n)/2048);StereoTieredIR f;f.prepare(h.data(),n,tiered);std::array<PartitionedIR<128>,4> ref;for(int p=0;p<4;++p)ref[p].prepare(h.data()+p*n,n);std::vector<std::array<float,2>> out(20000);for(int pass=0;pass<2;++pass){forbid=true;f.reset();for(auto& r:ref)r.reset();for(std::size_t i=0;i<out.size();++i){float l=.2f*std::sin(i*.07),r=.1f*std::cos(i*.13);auto y=f.process(l,r);auto a=ref[0].process(l)+ref[2].process(r),b=ref[1].process(l)+ref[3].process(r);worst=std::max({worst,std::abs(y[0]-a),std::abs(y[1]-b)});assert(std::abs(y[0]-a)<2e-5&&std::abs(y[1]-b)<2e-5);if(pass==0)out[i]=y;else assert(out[i]==y);}forbid=false;}}
 std::vector<float> h(4*16384);h[0]=.5;h[16384+1024]=.3;h[3*16384+16383]=.7;StereoTieredIR f;f.prepare(h.data(),16384);for(int i=0;i<17000;++i){auto y=f.process(i==0?1.f:0.f,i==0?1.f:0.f);assert(std::abs(y[0]-(i==0?.5f:0.f))<1e-6);assert(std::abs(y[1]-(i==1024?.3f:i==16383?.7f:0.f))<1e-6);}h[0]=std::numeric_limits<float>::infinity();bool threw=false;try{f.prepare(h.data(),16384);}catch(const std::invalid_argument&){threw=true;}assert(threw);std::printf("stereo tail: max error %.9g; reset, impulse timing, invalid IR and allocation pass\n",worst);
}
