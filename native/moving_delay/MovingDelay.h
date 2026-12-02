#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>

namespace skell::match {
// Experimental fixed-parameter streaming delay. No allocations, locks, or I/O
// during process(). Offline linked lookahead protector is NOT included.
// Prepare/reset off the audio callback. Parameters cannot be automated yet.
struct MovingRecipe {
    double rateHz{}, delayMs{}, depthMs{}, wet{}, panPhase{}, cutoffHz{}, gainDb{}, phase{};
};
class MovingDelay {
    static constexpr double pi=3.14159265358979323846;
    static constexpr std::size_t capacity=19204;
    struct Filter {
        double z1{},z2{};
        double process(double x,double b0,double b1,double b2,double a1,double a2) noexcept {
            const double y=b0*x+z1; z1=b1*x-a1*y+z2; z2=b2*x-a2*y;
            // Suppress subnormals in long silence.
            if(std::abs(z1)<1e-25) z1=0;
            if(std::abs(z2)<1e-25) z2=0;
            return y;
        }
    };
public:
    bool prepare(int rate,const MovingRecipe& p) noexcept {
        const double values[]={p.rateHz,p.delayMs,p.depthMs,p.wet,p.panPhase,p.cutoffHz,p.gainDb,p.phase};
        for(double x:values) if(!std::isfinite(x)) return false;
        if(rate<8000||rate>192000||p.rateHz<.1||p.rateHz>16||p.delayMs<2||p.delayMs>100||p.depthMs<0||p.depthMs>p.delayMs-1||2*pi*p.rateHz*p.depthMs/1000>.85||p.wet<0||p.wet>1||p.panPhase<0||p.panPhase>2*pi||p.cutoffHz<1000||p.cutoffHz>20000||p.gainDb< -18||p.gainDb>12||p.phase<0||p.phase>2*pi) return false;
        p_=p; rate_=rate; gain_=std::pow(10.,p.gainDb/20); base_=p.delayMs*rate/1000; depth_=p.depthMs*rate/1000;
        step_=2*pi*p.rateHz/rate;
        const double k=std::tan(pi*std::min(p.cutoffHz,.45*rate)/rate), norm=1/(1+std::sqrt(2.)*k+k*k);
        b0_=k*k*norm;b1_=2*b0_;b2_=b0_;a1_=2*(k*k-1)*norm;a2_=(1-std::sqrt(2.)*k+k*k)*norm;
        reset();return true;
    }
    void reset() noexcept { for(auto& a:history_) a.fill(0); filters_={}; pos_=0; phase_=p_.phase; }
    std::array<double,2> process(std::array<double,2> input) noexcept {
        if(rate_==0) return {};
        std::array<double,2> out{};
        for(std::size_t ch=0;ch<2;++ch){
            const double x=std::isfinite(input[ch])?std::clamp(input[ch],-64.,64.):0.;
            history_[ch][pos_]=filters_[ch].process(x,b0_,b1_,b2_,a1_,a2_);
            const double delay=base_+depth_*std::sin(phase_+ch*p_.panPhase);
            const auto k=static_cast<std::size_t>(std::ceil(delay)); const double f=k-delay;
            const auto at=[&](std::size_t age){return history_[ch][(pos_+capacity-age)%capacity];};
            const double y=-f*(f-1)*(f-2)*at(k+1)/6+(f+1)*(f-1)*(f-2)*at(k)/2-(f+1)*f*(f-2)*at(k-1)/2+(f+1)*f*(f-1)*at(k-2)/6;
            out[ch]=gain_*((1-p_.wet)*x+p_.wet*y);
        }
        pos_=(pos_+1)%capacity;phase_+=step_;if(phase_>=2*pi)phase_-=2*pi;
        return out;
    }
private:
    MovingRecipe p_{}; int rate_{}; double gain_{},base_{},depth_{},step_{},phase_{},b0_{},b1_{},b2_{},a1_{},a2_{}; std::size_t pos_{};
    std::array<std::array<double,capacity>,2> history_{};std::array<Filter,2> filters_{};
};
} // namespace skell::match
