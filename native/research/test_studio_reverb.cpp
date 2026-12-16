#include "StudioReverbBridge.h"
#include <cstdio>
extern bool tracking;
extern std::size_t allocations;
int main(){
 int cases=0;
 for(int rate:{44100,48000,96000,192000}){
  skell::match::StudioReverbSettings s;
  s.knobs.modDepth=0;s.wet=.3f;
  auto a=std::make_unique<skell::match::StudioReverbBridge>();
  auto b=std::make_unique<skell::match::StudioReverbBridge>();
  if(!a->prepare(rate,256,s)||!b->prepare(rate,127,s))return 1;
  std::vector<float> l(rate),r(rate),u,v;
  for(int i=0;i<rate/2;++i){l[i]=static_cast<float>(.15*std::sin(i*.04));r[i]=static_cast<float>(.11*std::cos(i*.07));}
  u=l;v=r;
  tracking=true;
  if(!a->process(l.data(),r.data(),l.size())||!b->process(u.data(),v.data(),u.size()))return 2;
  tracking=false;
  if(allocations)return 3;
  float delta=0;
  for(std::size_t i=0;i<l.size();++i){if(!std::isfinite(l[i])||!std::isfinite(r[i]))return 4;delta=std::max({delta,std::abs(l[i]-u[i]),std::abs(r[i]-v[i])});}
  if(delta!=0)return 5;
  std::printf("rate %d static block residual %.9g\n",rate,delta);++cases;
 }
 skell::match::StudioReverbBridge p;skell::match::StudioReverbSettings bad;bad.wet=2;
 if(p.prepare(44100,256,bad))return 6;
 std::printf("%d standalone reverb rates passed; zero callback allocations\n",cases);
}

