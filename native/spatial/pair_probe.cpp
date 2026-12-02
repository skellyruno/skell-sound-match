#include <SkellNative/SpatialSpectral.h>
#include <SkellNative/RefineLag.h>
#include <string_view>
#include <array>
#include <iostream>
#include <iomanip>
#include <limits>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <cstdio>
#endif
int main(int argc,char** argv){
    const bool refined=argc==2&&std::string_view(argv[1])=="--refined";
    if(argc!=1&&!refined)return 6;
    static_assert(sizeof(float)==4 && std::numeric_limits<float>::is_iec559,"float32 required");
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1)return 2;
#endif
    std::array<float,2048> row{};std::array<float,1024>a{},b{};
    std::cout<<std::setprecision(17);
    for(unsigned n=0;n<128;++n){
        std::cin.read(reinterpret_cast<char*>(row.data()),sizeof(row));
        if(std::cin.gcount()==0&&std::cin.eof())return std::cout?0:3;
        if(std::cin.gcount()!=static_cast<std::streamsize>(sizeof(row)))return 4;
        for(std::size_t i=0;i<a.size();++i){a[i]=row[2*i];b[i]=row[2*i+1];}
        if(refined){
            const auto lag=skellnative::spatial::refineLag(a.data(),b.data(),a.size(),64);
            std::cout<<lag.valid<<' '<<lag.samples<<' '<<lag.similarity<<' '<<lag.margin<<'\n';
        }else{
            const auto lag=skellnative::spatial::gccPhat(a.data(),b.data(),a.size(),64);
            std::cout<<lag.valid<<' '<<lag.samples<<' '<<lag.correlation<<' '<<lag.margin<<'\n';
        }
    }
    return std::cin.peek()==std::char_traits<char>::eof()&&std::cout?0:5;
}
