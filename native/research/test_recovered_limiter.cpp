#include "RecoveredLimiterBridge.h"
#include <cstdio>
#include <limits>
extern bool tracking;extern std::size_t allocations;
int main(){
 int cases=0;
 for(int rate:{32000,44100,48000,96000,192000}){
  skell::match::LimiterSettings s;s.attackMs=5;s.saturationDb=-3;
  skell::match::RecoveredLimiterBridge a,b;if(!a.prepare(rate,s)||!b.prepare(rate,s))return 1;
  std::vector<float> l(rate/2),r(l.size()),u,v;
  for(std::size_t i=0;i<l.size();++i){l[i]=static_cast<float>(1.7*std::sin(i*.13));r[i]=static_cast<float>(1.2*std::cos(i*.08));}u=l;v=r;
  tracking=true;
  for(std::size_t i=0;i<l.size();i+=127)if(!a.process(l.data()+i,r.data()+i,static_cast<int>(std::min<std::size_t>(127,l.size()-i))))return 2;
  for(std::size_t i=0;i<u.size();++i)if(!b.process(u.data()+i,v.data()+i,1))return 3;
  tracking=false;if(allocations||l!=u||r!=v)return 4;
  for(std::size_t i=0;i<l.size();++i)if(!std::isfinite(l[i])||!std::isfinite(r[i])||std::max(std::abs(l[i]),std::abs(r[i]))>1.000001f)return 5;
  a.reset();std::fill(l.begin(),l.end(),0.f);r=l;l[0]=r[0]=.2f;
  if(!a.process(l.data(),r.data(),static_cast<int>(l.size())))return 6;
  const auto at=static_cast<std::size_t>(a.latency());for(std::size_t i=0;i<at;++i)if(l[i]!=0)return 7;
  if(l[at]!=.2f)return 8;
  a.reset();std::fill(l.begin(),l.end(),0.f);r=l;if(!a.process(l.data(),r.data(),static_cast<int>(l.size())))return 9;
  for(float x:l)if(x!=0)return 10;
  l[0]=std::numeric_limits<float>::quiet_NaN();if(a.process(l.data(),r.data(),1))return 11;
  std::printf("%d Hz: exact blocks/reset, latency %zu, finite ceiling, zero callback allocations\n",rate,at);++cases;
 }
 skell::match::RecoveredLimiterBridge bad;skell::match::LimiterSettings s;s.holdMs=501;if(bad.prepare(44100,s))return 12;
 std::printf("PASS %d recovered limiter rates\n",cases);
}
