"""Compile the actual patched vertex function; protect native row spacing and unchanged source dimensions."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


@unittest.skipIf(os.name=='nt' or not shutil.which('g++'),'Requires case-sensitive Linux checkout and host C++')
class TitleLayout(unittest.TestCase):
    def test_native_title_vertices_fit_twenty_unit_rows_without_accumulating(self):
        if not (ROOT/'build/vn-ui_assets.h').exists():self.skipTest('Generate UI/branding first')
        with tempfile.TemporaryDirectory() as d:
            temp=Path(d);tree=temp/'tree';env=dict(os.environ,PUEBLO_VARIANT='vi')
            subprocess.run(['python3',str(ROOT/'tools/make_tree.py'),str(ROOT/'external/CubeEvil4'),str(ROOT),str(tree)],env=env,check=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            source=(tree/'src/game/id_sys.cpp').read_text();start=source.index('void IdCalcVertex(ID_UNIT* u)');stop=source.index('\n// Mover 1:',start);function=source[start:stop]
            draw_start=source.index('void IdGeneralTrans(ID_UNIT* u)');draw_stop=source.index('\n// Vertex format',draw_start);draw_function=source[draw_start:draw_stop]
            stub='''#include <cassert>
#include <cmath>
#include <vector>
using u8=unsigned char;
struct Vec {float x,y,z;};
struct ID_UNIT {int vtxType=0,classNo=41;float size_W=131,size_H=14;Vec ver[4];int be_flag=8,texId=164,trans_type=0,pow=0,type=0,markNo=2,blend_type=0,tex_flag=0;float col[4]={128,128,128,128};float mat[3][4]={};};
enum {IDC_TITLE_MENU=41};
struct System {int language=4;} systemState;
System* pSys=&systemState;
struct GXColor {u8 r,g,b,a;};constexpr float ZNEAR=1,ZFAR=100;
void GXSetFog(int,float,float,float,float,GXColor){}
struct Light {void setFog(){}} LightMgr;
ID_UNIT selectedUnit;
struct IDs {ID_UNIT* unitPtr(u8,int){return &selectedUnit;}} IdSys;
std::vector<ID_UNIT> draws;
void IdCommonTrans(ID_UNIT* u){draws.push_back(*u);}
void IdNegativeTrans(ID_UNIT*,int){}
void IdShimmerTrans(ID_UNIT*,int,int){}
'''
            checks='''int main(){ID_UNIT u;IdCalcVertex(&u);
assert(std::fabs((u.ver[0].y-u.ver[2].y)-21.0f)<0.001f);
assert(std::fabs((u.ver[1].x-u.ver[0].x)-196.5f)<0.001f);
assert(u.ver[0].y-u.ver[2].y<30);assert(u.size_H==14);assert(u.size_W==131);
IdCalcVertex(&u);assert(u.size_H==14);assert(u.ver[0].y-u.ver[2].y<30);
u.classNo=40;IdCalcVertex(&u);assert(u.ver[0].y-u.ver[2].y==14);
u.classNo=41;systemState.language=1;IdCalcVertex(&u);assert(u.ver[0].y-u.ver[2].y==14);
systemState.language=4;u.size_H=360;IdCalcVertex(&u);assert(u.ver[0].y-u.ver[2].y==360);
u.size_H=14;u.vtxType=1;u.mat[0][3]=-34;u.mat[1][3]=-58;IdCalcVertex(&u);u.markNo=2;selectedUnit.be_flag=0;IdGeneralTrans(&u);
assert(draws.size()==5);for(int i=0;i<4;i++)assert(draws[i].col[0]==0 && draws[i].col[3]==255);
assert(draws.back().col[0]==255 && draws.back().col[1]==255 && draws.back().col[3]==255);
assert(std::fabs(draws.back().mat[0][3]+(draws.back().ver[0].x+draws.back().ver[1].x)/2)<0.001f);
assert(draws.back().mat[1][3]==-48);assert(u.mat[0][3]==-34 && u.mat[1][3]==-58);
assert(u.col[0]==128 && u.col[3]==128);draws.clear();selectedUnit.be_flag=8;IdGeneralTrans(&u);assert(draws.empty());
u.markNo=1;IdGeneralTrans(&u);assert(draws.size()==5);assert(draws.back().col[0]==255 && draws.back().col[1]==220 && draws.back().col[2]==100);
}'''
            file=temp/'test.cpp';file.write_text(stub+function+draw_function+checks);exe=temp/'test'
            subprocess.run(['g++','-std=c++17','-D__3DS__','-DRE4_VN_TEXT','-fsanitize=address,undefined',str(file),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
