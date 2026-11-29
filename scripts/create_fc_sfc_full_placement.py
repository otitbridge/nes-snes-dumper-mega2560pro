"""Unrouted C100 placement, netlist-driven, two FC rotations compared."""
from pathlib import Path
import json, math, xml.etree.ElementTree as ET
import pcbnew as p
from html import escape
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hardware/fc_sfc/fc_sfc_dumper.kicad_pcb'
if OUT.exists():
 existing=p.LoadBoard(str(OUT))
 if list(existing.GetTracks()) or any(not z.GetIsRuleArea() for z in existing.Zones()):
  raise SystemExit('Refuse to overwrite board with tracks or configured copper zones')
def xy(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def mm(v):return p.ToMM(v.x),p.ToMM(v.y)
tree=ET.parse(ROOT/'hardware/fc_sfc/reports/netlist.xml')
locations=json.loads((ROOT/'docs/studies/fc_sfc_c100_positions.json').read_text())['positions_mm']
locations['J3']=locations.pop('FC_SLOT_CONCEPT')
# Signal-proximate revision; low resistors may be beneath shell projections (user approved).
locations.update(R8=[37,8],R11=[49,8],R12=[16,8],R9=[35,22],R13=[47,22],R10=[59,22],
 R2=[45,37],R3=[56,37],R1=[67,37],R4=[80,37],R5=[65,41],R6=[77,41],R7=[88,41],
 C1=[77.5,46],C2=[85,46],C3=[92.5,46],C4=[85,4],C5=[11.5,4],C6=[26,4])
for i,x in enumerate([20,36,40,44,54,58,62,66,74,78],18):locations[f'TP{i}']=[x,4]
b=p.BOARD();b.SetCopperLayerCount(4);b.GetDesignSettings().SetBoardThickness(p.FromMM(1.6))
fps={}
for comp in tree.findall('./components/comp'):
 ref=comp.get('ref');name=comp.findtext('footprint').split(':')[1]
 f=p.FootprintLoad(str(ROOT/'hardware/footprints/Dumper.pretty'),name);assert f
 f.SetFPID(p.LIB_ID('Dumper',name))
 for field in comp.findall('./fields/field'):
  if field.get('name') in ('Footprint','Datasheet','Description'):continue
  f.SetField(field.get('name'),field.text or '');f.GetField(field.get('name')).SetVisible(False);f.GetField(field.get('name')).SetLayer(p.F_Fab)
 f.SetExcludedFromBOM(ref.startswith(('JP','TP')))
 f.SetReference(ref);f.SetValue(comp.findtext('value'));f.SetPath(p.KIID_PATH('/'+comp.findtext('tstamps')))
 b.Add(f);f.SetPosition(xy(*locations[ref]));f.Value().SetVisible(False)
 f.Reference().SetTextSize(xy(.8,.8));f.Reference().SetTextThickness(p.FromMM(.12));fps[ref]=f
 if ref.startswith('R'):f.Reference().SetPosition(xy(locations[ref][0]+3.81,locations[ref][1]))
 if ref in ['C4','C5','C6']:f.Reference().SetPosition(xy(locations[ref][0],7))
# Connector labels are retained on fabrication layer where nearby low resistors occupy silk.
for ref in ['J1','J3']:
 for item in fps[ref].GraphicalItems():
  if isinstance(item,p.PCB_TEXT) and 'LABEL' in item.GetText():item.SetLayer(p.F_Fab)
fps['J3'].Reference().SetPosition(xy(30,15))
fps['J1'].Reference().SetPosition(xy(50,30))
for net in tree.findall('./nets/net'):
 n=p.NETINFO_ITEM(b,net.get('name'));b.Add(n)
 for node in net.findall('node'):
  pads=[pad for pad in fps[node.get('ref')].Pads() if pad.GetNumber()==node.get('pin')];assert len(pads)==1;pads[0].SetNet(n)
for ref in ['H1','H2','H3','H4']:
 f=p.FootprintLoad(str(ROOT/'hardware/footprints/Dumper.pretty'),'MountingHole_M3_D3.2_Keepout8');f.SetReference(ref);b.Add(f);f.SetPosition(xy(*locations[ref]));f.Value().SetVisible(False);f.Reference().SetPosition(xy(locations[ref][0]+(5 if locations[ref][0]<50 else -5),locations[ref][1]));fps[ref]=f
# Exact same direct GPIO endpoint set for both rotations; omit power and NC.
pairs=[]
for net in tree.findall('./nets/net'):
 nodes=[(n.get('ref'),n.get('pin')) for n in net.findall('node')]
 fc=[pin for ref,pin in nodes if ref=='J3'];mega=[pin for ref,pin in nodes if ref=='U1']
 if fc and mega and not net.get('name').startswith('unconnected-') and net.get('name').removeprefix('/') not in ['+5V','GND']:
  for pin in fc:pairs.append((pin,mega[0],net.get('name')))
def coord(ref,pin):return mm(next(pad for pad in fps[ref].Pads() if pad.GetNumber()==pin).GetPosition())
metrics=[]
for angle in [0,180]:
 fps['J3'].SetOrientationDegrees(angle)
 lengths=[math.dist(coord('J3',a),coord('U1',c)) for a,c,_ in pairs]
 metrics.append(dict(angle=angle,label='+Y' if angle==0 else '-Y',gpio_connections=len(pairs),straight_sum_mm=round(sum(lengths),3),max_mm=round(max(lengths),3)))
selected=min(metrics,key=lambda r:r['straight_sum_mm']);fps['J3'].SetOrientationDegrees(selected['angle'])
for start,end in [((0,0),(100,0)),((100,0),(100,100)),((100,100),(0,100)),((0,100),(0,0))]:
 s=p.PCB_SHAPE();s.SetShape(p.SHAPE_T_SEGMENT);s.SetStart(xy(*start));s.SetEnd(xy(*end));s.SetLayer(p.Edge_Cuts);s.SetWidth(p.FromMM(.05));b.Add(s)
# Conservative keepout squares for the four hardware areas on all copper layers.
for ref in ['H1','H2','H3','H4']:
 x,y=locations[ref];z=p.ZONE(b);z.SetIsRuleArea(True);layers=p.LSET()
 for layer in [p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu]:layers.AddLayer(layer)
 z.SetLayerSet(layers);z.SetDoNotAllowTracks(True);z.SetDoNotAllowVias(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False)
 outline=z.Outline();outline.NewOutline()
 for xx,yy in [(x-4,y-4),(x+4,y-4),(x+4,y+4),(x-4,y+4)]:q=xy(xx,yy);outline.Append(q.x,q.y)
 b.Add(z)
p.SaveBoard(str(OUT),b)
loaded=p.LoadBoard(str(OUT));assert len(list(loaded.GetFootprints()))==55 and not list(loaded.GetTracks())
actual={(f.GetReference(),a.GetNumber()):a.GetNetname() for f in loaded.GetFootprints() for a in f.Pads()}
for net in tree.findall('./nets/net'):
 for n in net.findall('node'):assert actual[(n.get('ref'),n.get('pin'))]==net.get('name')
# Render real footprint pad/body/courtyard geometries; SVG only.
def svg(angle,wires=False):
 fps['J3'].SetOrientationDegrees(angle)
 out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-7 -10 114 119" width="912" height="952">','<rect x="-7" y="-10" width="114" height="119" fill="white"/>','<rect x="0" y="0" width="100" height="100" fill="#eef7f1" stroke="#234" stroke-width=".3"/>']
 def text(x,y,t,size=1.3):out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" font-family="sans-serif">{escape(t)}</text>')
 text(50,-6,'C100 / ALL 51 CIRCUIT PARTS + 4 MOUNTS / UNROUTED',2)
 text(50,-2,f'FC label {"+Y / SFC side" if angle==0 else "-Y / upper edge"}; center spacing 15 mm',1.7)
 for ref,f in fps.items():
  for g in f.GraphicalItems():
   if isinstance(g,p.PCB_SHAPE) and g.GetShape()==p.SHAPE_T_RECT and g.GetLayer() in [p.F_Fab,p.F_CrtYd]:
    x,y=mm(g.GetStart());xx,yy=mm(g.GetEnd());out.append(f'<rect x="{min(x,xx)}" y="{min(y,yy)}" width="{abs(xx-x)}" height="{abs(yy-y)}" fill="none" stroke="{ "#aaa" if g.GetLayer()==p.F_CrtYd else "#456"}" stroke-width=".15"/>')
  if ref.startswith('H'):
   x,y=locations[ref];out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="#c90" stroke-width=".2"/>')
  for a in f.Pads():
   x,y=mm(a.GetPosition());r=p.ToMM(a.GetSize().x)/2;dr=p.ToMM(a.GetDrillSize().x)/2
   out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#b88b34"/><circle cx="{x}" cy="{y}" r="{dr}" fill="white"/>')
  x,y=mm(f.Reference().GetPosition());text(x,y,ref,1.1)
 if wires:
  for a,c,_ in pairs:
   x,y=coord('J3',a);xx,yy=coord('U1',c);out.append(f'<path d="M{x},{y} L{xx},{yy}" stroke="#3578a5" opacity=".35" stroke-width=".15"/>')
 text(50,104,'Shell stop confirmed; electrical exclusion / physical fit NOT verified',1.5)
 out.append('</svg>');return '\n'.join(out)+'\n'
for angle in [0,180]:(ROOT/f'hardware/layout/fc_orientation_{angle}.svg').write_text(svg(angle,True))
(ROOT/'hardware/layout/fc_sfc_c100.svg').write_text(svg(selected['angle']))
report=dict(status='PASSIVES_RELOCATED_TP_RENUMBERED_UNROUTED',positions_mm=locations,comparison=metrics,selected=selected,method='Sum of direct FC-to-Mega GPIO pad distances; not routed length; no power/NC',copper_layers=4,parts=55,tracks=0,electrical_exclusion='UNVERIFIED')
(ROOT/'docs/studies/fc_sfc_full_placement.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(metrics));print('PASS: 55 footprints, exact pad nets, 4 layers, no tracks')
