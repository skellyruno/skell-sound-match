#include "MovingDelay.h"
#include <chrono>
#include <iostream>
#include <memory>
#include <vector>
int main(){
    using namespace skell::match;
    constexpr int count=8,block=127,seconds=15;
    for(int rate:{44100,48000,96000,192000}){
        auto engines=std::make_unique<std::array<MovingDelay,count>>();
        for(int i=0;i<count;++i)if(!(*engines)[i].prepare(rate,{8.675,15,8,.65,3.141592653589793,6000,0.,.1*i}))return 1;
        std::array<std::array<double,2>,block> in{};
        std::uint32_t seed=1234;for(auto& x:in){seed=1664525u*seed+1013904223u;double v=(static_cast<double>(seed)/4294967296.-.5)*.08;x={v,v};}
        const int blocks=rate*seconds/block;int misses=0;double maxUs=0,totalUs=0,checksum=0;const double deadline=1e6*block/rate;
        for(int b=0;b<blocks;++b){const auto start=std::chrono::steady_clock::now();for(auto& engine:*engines)for(auto x:in){auto y=engine.process(x);if(!std::isfinite(y[0])||!std::isfinite(y[1]))return 2;checksum+=y[0]+y[1];}
            const double us=std::chrono::duration<double,std::micro>(std::chrono::steady_clock::now()-start).count();totalUs+=us;maxUs=std::max(maxUs,us);misses+=us>deadline;
        }
        std::cout<<rate<<" rate, "<<blocks<<" blocks, mean "<<totalUs/blocks<<" us, max "<<maxUs<<" us, budget "<<deadline<<" us, misses "<<misses<<", checksum "<<checksum<<'\n';
    }
}
