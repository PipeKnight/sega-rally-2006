"""Check the patched VIF fast paths against the previous unpacker on x64.

Pass the prepared ps2-native-recomp source directory and a clang++ or g++
path. No game files are read. Times are indicative, in nanoseconds.
"""
import argparse,shutil
from pathlib import Path
import tempfile,subprocess,os
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("backend", type=Path)
parser.add_argument("--compiler", default="clang++")
args=parser.parse_args()
s=(args.backend/"runtime/src/vif.cpp").read_text()
new=s[s.index("void unpack(int unit"):s.index('std::uint32_t data_words(')]
fn=new[:new.index("    // A one-row fill cycle")]+new[new.index("    if (!masked && !(wl > cl)"):]
a=s[s.index('std::uint8_t *vu_data'):s.index("std::uint32_t unpack_words(")]
b=s[s.index('#if defined(__SSE4_1__)\n// One element'):s.index("void unpack(int unit")]
assert fn!=new
cpp=r"""
#include <algorithm>
#include <cstring>
#include <cstdio>
#include <cstdint>
#include <chrono>
#include <immintrin.h>
#include <random>
struct Unit {unsigned mode,cycle,tops,mask,num,row[4],col[4];};
struct Ctx {Unit &u; bool dry;};
std::uint8_t g_vu1_mem[16384],g_vu0_mem[4096],g_dry_run[16384];
"""+a+b+fn.replace("void unpack(","void baseline(")+new+r"""
int main(){
    std::mt19937 rand(6107);
    unsigned data[1024];
    for(auto &x:data)x=rand();
    unsigned char keep[16384],ref[16384];
    for(auto &x:keep)x=rand();
    for(unsigned i=0;i<60000;++i){
        unsigned op=i%4==0?0x62:i%4==1?0x6c:i%4==2?0x7e:0x60+(rand()%32);
        unsigned num=rand()%256;
        int unit=rand()%2; bool dry=(i%7==0);
        unsigned cmd=op<<24 | num<<16 | (rand()&0xc3ff);
        Unit u{};
        u.mode=i%5?0:rand()%4;u.mask=i%3?0xffffff55:rand();
        u.num=num;u.tops=rand()%1024;
        u.cycle=i%4==2?0x100:i%3?0x101:rand()%65536;
        for(auto &v:u.row)v=rand();
        for(auto &v:u.col)v=rand();
        if (i%37==0) {cmd=0x6c000000 | (i&255);u.cycle=0;u.mode=0;}
        if (i%37==1) {cmd=0x62000000 | (i&16383);u.cycle=0x101;u.mode=0;}
        if (i%37==2) {cmd=0x7e0000fe;u.cycle=0x100;u.mask=0x55;}
        auto v=u;
        auto p=dry?g_dry_run:vu_data(unit);
        unsigned len=vu_qwords(unit)*16;
        std::memcpy(p,keep,len);
        baseline(unit,cmd,data,{u,dry});
        std::memcpy(ref,p,len);
        std::memcpy(p,keep,len);
        unpack(unit,cmd,data,{v,dry});
        if(std::memcmp(ref,p,len)||std::memcmp(&u,&v,sizeof u)){std::printf("fail %u %x\n",i,cmd);return 1;}
    }
    puts("60000 vectors identical");
    for(unsigned cmd:{0x620e0000u,0x6c070000u,0x7e170000u,0x65160000u}){
      Unit u{};u.mask=0x55;u.cycle=(cmd>>24)==0x7e?256:257;
      printf("%02x ns/call old new new old",cmd>>24);
      for(auto f:{baseline,unpack,unpack,baseline}){
        auto t=std::chrono::steady_clock::now();
        for(int i=0;i<1000000;++i) f(1,cmd+(i&511),data,{u,false});
        printf(" %.2f",std::chrono::duration<double,std::nano>(std::chrono::steady_clock::now()-t).count()/1000000);
      } puts("");
    }
}"""
cc=Path(shutil.which(args.compiler) or args.compiler).resolve(strict=True)
env=dict(os.environ,PATH=str(cc.parent)+os.pathsep+os.environ.get('PATH',''))
with tempfile.TemporaryDirectory() as t:
 d=Path(t)
 f=d/'check.cpp'
 f.write_text(cpp)
 for flag in ['-msse4.1','-mno-sse4.1']:
  print(flag,flush=True)
  subprocess.run([cc,'-std=c++20','-O3',flag,f,'-o',d/'check.exe'],env=env,check=True)
  subprocess.run([d/'check.exe'],env=env,check=True)
