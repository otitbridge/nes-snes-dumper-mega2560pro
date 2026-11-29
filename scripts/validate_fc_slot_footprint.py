"""Independent dimension and numbering checks against measured FC60 requirements."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def validate(text):
    pads=re.findall(r'\(pad "(\d+)" thru_hole circle \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\) \(drill ([\d.]+)\)',text)
    assert len(pads)==60
    p={int(n):tuple(map(float,(x,y,w,h,d))) for n,x,y,w,h,d in pads}
    assert set(p)==set(range(1,61))
    for n,(x,y,w,h,d) in p.items():
        assert (w,h,d)==(1.524,1.524,0.762)
        assert abs(x-(-36.83+((n-1)%30)*2.54))<1e-6
        assert y==(2.54 if n<=30 else -2.54)
    assert '(start -41.65 -4.65) (end 41.65 4.65)' in text
    assert '(start -42.15 -5.15) (end 42.15 5.15)' in text
    return True
if __name__=='__main__':
    s=(ROOT/'hardware/footprints/Dumper.pretty/FC60_Label_PosY.kicad_mod').read_text()
    validate(s)
    for bad in [s.replace('(drill 0.762)','(drill 0.8)',1),s.replace('(at -36.83 2.54)','(at 36.83 2.54)',1),s.replace('(pad "31"','(pad "1"',1)]:
        try:validate(bad)
        except AssertionError:pass
        else:raise AssertionError('Fault not detected')
    print('PASS: 60 pads, numbering, pitch, row spacing, drill, land, body/courtyard; 3 injected faults detected')
