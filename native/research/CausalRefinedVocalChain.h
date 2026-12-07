#pragma once
#include "CausalVocalTransfer.h"
#include "CausalVocalRefinement.h"
namespace skell::match {
// Standalone streaming research chain. Fixed dry FIFO aligns the nonlinear detector.
class CausalRefinedVocalChain {
public:
 bool prepare(const float* kernel,std::size_t length,int kind,std::size_t lead,double rate,const VocalRefinementSettings& cfg){ready=false;if(lead>512||!transfer.prepare(kernel,length,kind,lead,rate,0,-4,8)||!finish.prepare(rate,cfg))return false;delay=lead;reset();ready=true;return true;}
 std::size_t latencyFrames()const noexcept{return delay+finish.latencyFrames();}
 void reset()noexcept{transfer.reset();finish.reset();dry.fill({0,0});pos=filled=0;}
 bool process(float& l,float& r)noexcept{if(!ready)return false;float dl=l,dr=r;if(!transfer.processRaw(l,r))return false;if(delay){auto prev=dry[pos];dry[pos]={dl,dr};if(++pos==delay)pos=0;dl=prev[0];dr=prev[1];if(filled<delay){++filled;l=r=0;return true;}}return finish.process(dl,dr,l,r);}
private:
 CausalVocalTransfer transfer;CausalVocalRefinement finish;std::array<std::array<float,2>,512> dry{};std::size_t delay=0,pos=0,filled=0;bool ready=false;
};
}
