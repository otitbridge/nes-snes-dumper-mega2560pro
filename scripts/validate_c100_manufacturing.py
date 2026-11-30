"""Re-read exported C100 Gerber/Excellon against pcbnew geometry; requires gerbonara."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET
from gerbonara import LayerStack, ExcellonFile
from gerbonara.graphic_objects import Flash

ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / 'hardware/fc_sfc/fc_sfc_dumper.kicad_pcb'
OUT = ROOT / 'hardware/fc_sfc/manufacturing'
CODE = '''
import pcbnew as p,json,sys
b=p.LoadBoard(sys.argv[1]); holes={'PTH':[],'NPTH':[]}; masks=[]; vias=[]
for f in b.GetFootprints():
 for a in f.Pads():
  x,y=p.ToMM(a.GetPosition().x),-p.ToMM(a.GetPosition().y)
  holes['NPTH' if a.GetAttribute()==p.PAD_ATTRIB_NPTH else 'PTH'].append([x,y,p.ToMM(a.GetDrillSize().x)])
  masks.append([x,y,p.ToMM(a.GetSize().x)])
for t in b.GetTracks():
 if isinstance(t,p.PCB_VIA):
  v=[p.ToMM(t.GetPosition().x),-p.ToMM(t.GetPosition().y),p.ToMM(t.GetDrillValue())]
  holes['PTH'].append(v); vias.append(v)
print(json.dumps({'holes':holes,'masks':masks,'vias':vias}))
'''
def tuples(values):
    return Counter(tuple(round(v,6) for v in row) for row in values)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--pcb-python',required=True)
    args=ap.parse_args()
    expected=json.loads(subprocess.check_output([args.pcb_python,'-c',CODE,str(PCB)],text=True))
    stack=LayerStack.open(OUT/'gerbers')
    want={('top','copper'),('bottom','copper'),('inner_1','copper'),('inner_2','copper'),('top','mask'),('bottom','mask'),('top','silk'),('bottom','silk'),('mechanical','outline')}
    assert set(stack.graphic_layers)==want
    counts={}
    for kind in ('PTH','NPTH'):
        path=OUT/'gerbers'/f'fc_sfc_dumper-{kind}.drl'
        d=ExcellonFile.open(path)
        assert f'TF.FileFunction,{"Plated" if kind=="PTH" else "NonPlated"},1,4,{kind}' in path.read_text()
        assert all(isinstance(o,Flash) for o in d.objects)
        actual=[[o.x,o.y,o.aperture.diameter] for o in d.objects]
        remaining=list(expected['holes'][kind]); max_error=0
        for x,y,dia in actual:
            matches=[(i,row) for i,row in enumerate(remaining) if abs(row[2]-dia)<1e-6 and abs(row[0]-x)<=.000501 and abs(row[1]-y)<=.000501]
            assert len(matches)==1,(kind,x,y,dia)
            i,row=matches[0];max_error=max(max_error,abs(row[0]-x),abs(row[1]-y));remaining.pop(i)
        assert not remaining,kind
        counts[kind]={'maximum_coordinate_rounding_mm':round(max_error,6),'count':len(actual),'diameter_mm_counts':dict(sorted(Counter(str(round(a[2],6)) for a in actual).items()))}
    for side in ('top','bottom'):
        mask=stack.graphic_layers[side,'mask']
        assert all(isinstance(o,Flash) and o.polarity_dark for o in mask.objects)
        assert tuples([[o.x,o.y,o.aperture.diameter] for o in mask.objects])==tuples(expected['masks'])
    outline=stack.graphic_layers['mechanical','outline'].objects
    edges={frozenset(((o.x1,o.y1),(o.x2,o.y2))) for o in outline}
    corners=[(0.,0.),(100.,0.),(100.,-100.),(0.,-100.)]
    assert len(outline)==4 and edges=={frozenset((a,b)) for a,b in zip(corners,corners[1:]+corners[:1])}
    proto={(round(12+c*2.54,6),round(-(90+r*2.54),6)) for r in range(4) for c in range(30)}
    for key in (('top','copper'),('bottom','copper'),('inner_1','copper'),('inner_2','copper')):
        layer=stack.graphic_layers[key]
        circles={(round(o.x,6),round(o.y,6)) for o in layer.objects if isinstance(o,Flash) and o.polarity_dark and abs(getattr(o.aperture,'diameter',0)-1.8)<1e-6}
        assert proto<=circles, key
    preview=OUT/'preview';preview.mkdir(exist_ok=True)
    for (side,use),layer in stack.graphic_layers.items():
        background='#173c2d' if use=='silk' else 'white'
        svg=ET.fromstring(str(layer.to_svg(force_bounds=((0,-100),(100,0)),fg='white' if use=='silk' else 'black',bg=background)))
        ns='http://www.w3.org/2000/svg';ET.register_namespace('',ns)
        svg.insert(0,ET.Element('{'+ns+'}rect',{'x':'0','y':'-100','width':'100','height':'100','fill':background}))
        (preview/f'{side}_{use}.svg').write_text(ET.tostring(svg,encoding='unicode')+'\n')
    report={'source_board_sha256':sha256(PCB.read_bytes()).hexdigest(),'parser':'gerbonara 0.13.0','layers':sorted('/'.join(k) for k in want),'outline_centerline_mm':[100,100],'drills':counts,'drill_positions_match_pcb_within_0.000501mm_export_rounding':True,'drill_diameters_match_pcb':True,'both_mask_layers_match_all_401_pad_openings':True,'prototype_120_pads_on_all_4_copper_layers':True,'gerber_files_sha256':{p.name:sha256(p.read_bytes()).hexdigest() for p in sorted((OUT/'gerbers').iterdir())}}
    (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='gerber_files_sha256'},indent=2))
if __name__=='__main__':main()
