"""Prepare a private, pinned GPL-3.0 Gridline limiter research dependency.

The DSP body remains byte-identical within the selected source slice. The
minimal standalone shim supplies its parameter/state interface, not a new law.
Never commit generated source or use this as a full FL-state decoder.
"""
import argparse
import hashlib
from pathlib import Path
import re

SOURCE_SHA256='020951841e6ece6c05d3db9324616ef395e23d597c4636fe5cda52831329577e'


def prepare(source,output):
    raw=Path(source).read_bytes().replace(b'\r\n',b'\n').rstrip(b'\n')+b'\n'
    if hashlib.sha256(raw).hexdigest()!=SOURCE_SHA256:raise ValueError('Pinned Gridline dynamics source differs')
    text=raw.decode('utf8');body=text.split('namespace {\n',1)[1].split('// ======================================================================= Compressor',1)[0]
    names=sorted(set(re.findall(r'\bLim[A-Za-z0-9_]+\b',body))-{'LimiterK2','LimComp'})
    prefix='''// Generated from pinned GPL-3.0 Gridline EffectsDynK2.cpp; keep upstream LICENSE.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <memory>
#include <vector>
namespace skell_limiter_dependency {
namespace pp { enum Index { '''+', '.join(names)+''', Count }; }
struct PluginState { std::vector<float> params; };
struct ProcessContext { double sampleRate=44100.; };
struct SideIo { const float* scL=nullptr; const float* scR=nullptr; };
struct Effect { virtual ~Effect()=default; virtual void setSideIo(const SideIo&){};
 virtual void process(const PluginState&,const ProcessContext&,float*,float*,int)=0;
 virtual void reset()=0; virtual float meter()const{return 0;} virtual float inputLevel()const{return 0;}
 virtual int meters(float*,int)const{return 0;} virtual int latencyFor(const PluginState&,double)const{return 0;} };
namespace dsp { inline double dbToGain(double db){return std::pow(10.0,db/20.0);}
 inline double gainToDb(double g){return g>1e-9?20.0*std::log10(g):-180.0;} }
using namespace dsp;
inline float prm(const PluginState&,int,float);
inline int iprm(const PluginState&,int,int);
'''
    result=prefix+body+'\n} // namespace skell_limiter_dependency\n';output=Path(output)
    if output.exists():
        if output.read_text(encoding='utf8')!=result:raise FileExistsError(output)
    else:
        with output.open('x',encoding='utf8',newline='\n')as stream:stream.write(result)
    return dict(source_sha256=SOURCE_SHA256,generated_sha256=hashlib.sha256(result.encode()).hexdigest(),parameter_count=len(names))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('source',type=Path);parser.add_argument('output',type=Path);a=parser.parse_args();print(prepare(a.source,a.output))
