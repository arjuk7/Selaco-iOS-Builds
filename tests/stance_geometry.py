"""Run the exact UIKit zone geometry and direction code at common landscape sizes."""
from pathlib import Path
import subprocess
import tempfile

source = Path("overlays/gzselaco-ios/i_touch_view.mm").read_text()
geometry = source[source.index("static CGRect StanceCorner"):source.index("static void DrawStanceCorner")]
program = """
#include <algorithm>
#include <cmath>
#include <cassert>
using CGFloat = double;
struct CGPoint { double x,y; };
struct CGRect { double x,y,w,h; };
#define MIN std::min
#define CGRectGetWidth(r) ((r).w)
#define CGRectGetHeight(r) ((r).h)
#define CGRectGetMaxX(r) ((r).x+(r).w)
#define CGRectGetMaxY(r) ((r).y+(r).h)
#define CGRectMake(x,y,w,h) CGRect{x,y,w,h}
""" + geometry + """
int main() {
    for (CGRect b : {CGRect{0,0,568,320}, CGRect{0,0,667,375}, CGRect{0,0,844,390}, CGRect{0,0,956,440}, CGRect{0,0,1024,768}}) {
        auto r=StanceCorner(b);
        assert(r.x+r.w==b.w && r.y+r.h==b.h && r.w<=144 && r.h<=80);
        CGPoint p{r.x+r.w/2,r.y+r.h/2};
        assert(StanceSwipe(p,{p.x,p.y-18})==-1 && StanceSwipe(p,{p.x,p.y+18})==1);
        assert(!StanceSwipe(p,{p.x+18,p.y+4}) && !StanceSwipe(p,{p.x,p.y+8}));
    }
}
"""
with tempfile.TemporaryDirectory() as tmp:
    test = Path(tmp)/"stance.cpp"
    test.write_text(program)
    binary = test.with_suffix("")
    subprocess.run(["c++","-std=c++17",str(test),"-o",str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
