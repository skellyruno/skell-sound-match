#include "MovingDelay.h"
#include <iostream>
#include <cstdlib>
#include <limits>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <cstdio>
#endif
int main(int argc,char** argv){
    static_assert(sizeof(double)==8 && std::numeric_limits<double>::is_iec559);
    if(argc!=10)return 2;
#ifdef _WIN32
    if(_setmode(_fileno(stdin),_O_BINARY)==-1||_setmode(_fileno(stdout),_O_BINARY)==-1)return 2;
#endif
    skell::match::MovingRecipe p{std::atof(argv[2]),std::atof(argv[3]),std::atof(argv[4]),std::atof(argv[5]),std::atof(argv[6]),std::atof(argv[7]),std::atof(argv[8]),std::atof(argv[9])};
    skell::match::MovingDelay engine;if(!engine.prepare(std::atoi(argv[1]),p))return 3;
    std::array<double,2> x{};while(std::cin.read(reinterpret_cast<char*>(x.data()),sizeof(x))){auto y=engine.process(x);std::cout.write(reinterpret_cast<const char*>(y.data()),sizeof(y));}
    return std::cin.eof()&&std::cin.gcount()==0&&std::cout?0:4;
}
