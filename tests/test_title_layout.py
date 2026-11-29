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
            stub='''#include <cassert>
#include <cmath>
struct Vec {float x,y,z;};
struct ID_UNIT {int vtxType=0,classNo=41;float size_W=131,size_H=14;Vec ver[4];};
enum {IDC_TITLE_MENU=41};
struct System {int language=2;} systemState;
System* pSys=&systemState;
'''
            checks='''int main(){ID_UNIT u;IdCalcVertex(&u);
assert(std::fabs((u.ver[0].y-u.ver[2].y)-24.5f)<0.001f);
assert(u.ver[0].y-u.ver[2].y<30);assert(u.size_H==14);assert(u.size_W==131);
IdCalcVertex(&u);assert(u.size_H==14);assert(u.ver[0].y-u.ver[2].y<30);
u.classNo=40;IdCalcVertex(&u);assert(u.ver[0].y-u.ver[2].y==14);
u.classNo=41;systemState.language=1;IdCalcVertex(&u);assert(u.ver[0].y-u.ver[2].y==14);
systemState.language=2;u.size_H=360;IdCalcVertex(&u);assert(u.ver[0].y-u.ver[2].y==360);
}'''
            file=temp/'test.cpp';file.write_text(stub+function+checks);exe=temp/'test'
            subprocess.run(['g++','-std=c++17','-D__3DS__','-DRE4_VN_TEXT','-fsanitize=address,undefined',str(file),'-o',str(exe)],check=True)
            subprocess.run([str(exe)],check=True)
