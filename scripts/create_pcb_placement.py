"""Generate unrouted C85 PCB with KiCad's bundled Python/pcbnew. Overwrites PCB."""
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p
import math
from layout_positions import c65_position

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'hardware/schematic/sfc_dumper.kicad_pcb'
if OUT.exists() and list(p.LoadBoard(str(OUT)).GetTracks()):
    raise SystemExit('Refuse to overwrite routed PCB. Use the saved routing input or edit the current board explicitly.')
tree = ET.parse(ROOT/'hardware/schematic/reports/netlist.xml')
b = p.BOARD()
b.SetCopperLayerCount(4)
b.GetDesignSettings().SetBoardThickness(p.FromMM(1.6))
def pos(x,y):
    return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
locations = {'J1':(50,5), 'U1':(1.5,24)}
for ref,x,y in [('R1',6,14),('R2',18,14),('R3',6,20),('R4',18,20),('R5',6,40),('R6',18,40),('R7',6,45),('C1',29,14),('C2',37,14),('C3',35,20),('JP1',29,40),('JP2',36,40)]:
    x,y=c65_position(ref,x,y)
    locations[ref]=(x+56,y+13)
for i in range(17):
    x,y=c65_position(f'TP{i+1}',18+i%9*2.54,44+i//9*4)
    locations[f'TP{i+1}']=(x+56,y+13)
locations = {ref:(x,y+10) for ref,(x,y) in locations.items()}
footprints={}
for comp in tree.findall('./components/comp'):
    ref=comp.get('ref')
    name=comp.findtext('footprint').split(':',1)[1]
    fp=p.FootprintLoad(str(ROOT/'hardware/footprints/Dumper.pretty'),name)
    assert fp is not None, name
    fp.SetReference(ref)
    fp.SetValue(comp.findtext('value'))
    fp.SetPath(p.KIID_PATH('/'+comp.findtext('tstamps')))
    b.Add(fp)
    fp.SetPosition(pos(*locations[ref]))
    # Compact TP reference labels; inherited -2 mm offset keeps holes clear.
    fp.Reference().SetTextSize(pos(.8,.8))
    fp.Reference().SetTextThickness(p.FromMM(.12))
    fp.Value().SetVisible(False)
    footprints[ref]=fp
for net in tree.findall('./nets/net'):
    n=p.NETINFO_ITEM(b,net.get('name'))
    b.Add(n)
    for node in net.findall('node'):
        pads=[pad for pad in footprints[node.get('ref')].Pads() if pad.GetNumber()==node.get('pin')]
        assert len(pads)==1
        pads[0].SetNet(n)
for ref,xy in zip(('H1','H2','H3','H4'),((5,5),(95,5),(5,80),(95,80))):
    fp=p.FootprintLoad(str(ROOT/'hardware/footprints/Dumper.pretty'),'MountingHole_M3_D3.2_Keepout8')
    fp.SetReference(ref);fp.Value().SetVisible(False)
    b.Add(fp);fp.SetPosition(pos(*xy))
    fp.Reference().SetPosition(pos(xy[0]+(5 if xy[0]<50 else -5),xy[1]))
    locations[ref]=xy
    zone=p.ZONE(b)
    zone.SetIsRuleArea(True)
    layers=p.LSET()
    for layer in (p.F_Cu,p.In1_Cu,p.In2_Cu,p.B_Cu): layers.AddLayer(layer)
    zone.SetLayerSet(layers)
    zone.SetDoNotAllowTracks(True);zone.SetDoNotAllowVias(True)
    zone.SetDoNotAllowZoneFills(True)
    zone.SetDoNotAllowPads(False);zone.SetDoNotAllowFootprints(False)
    outline=zone.Outline();outline.NewOutline()
    # Circumscribed polygon conservatively contains the 8 mm circle.
    radius=4/math.cos(math.pi/32)
    for i in range(32):
        angle=2*math.pi*i/32
        point=pos(xy[0]+radius*math.cos(angle),xy[1]+radius*math.sin(angle))
        outline.Append(point.x,point.y)
    b.Add(zone)
for start,end in [((0,0),(100,0)),((100,0),(100,85)),((100,85),(0,85)),((0,85),(0,0))]:
    line=p.PCB_SHAPE()
    line.SetShape(p.SHAPE_T_SEGMENT)
    line.SetStart(pos(*start));line.SetEnd(pos(*end))
    line.SetLayer(p.Edge_Cuts);line.SetWidth(p.FromMM(.05))
    b.Add(line)
# Mechanical review guides, not copper or fabrication outlines.
for start,end in [((0,27),(100,27)),((-10,48),(2,48)),((-10,58),(2,58))]:
    line=p.PCB_SHAPE();line.SetShape(p.SHAPE_T_SEGMENT)
    line.SetStart(pos(*start));line.SetEnd(pos(*end))
    line.SetLayer(p.Dwgs_User);line.SetWidth(p.FromMM(.15));b.Add(line)
p.SaveBoard(str(OUT),b)
loaded=p.LoadBoard(str(OUT))
assert loaded.GetCopperLayerCount()==4
assert len(list(loaded.GetFootprints()))==35
assert len(list(loaded.GetTracks()))==0
actual={(fp.GetReference(),pad.GetNumber()):pad.GetNetname() for fp in loaded.GetFootprints() for pad in fp.Pads()}
for net in tree.findall('./nets/net'):
    for node in net.findall('node'):
        assert actual[(node.get('ref'),node.get('pin'))]==net.get('name')
assert all((fp.GetPosition().x,fp.GetPosition().y)==(pos(*locations[fp.GetReference()]).x,pos(*locations[fp.GetReference()]).y) for fp in loaded.GetFootprints())
print('PASS: 31 electrical footprints + 4 mounting holes, 4 copper layers, C85 positions, all exported pad nets; unrouted')
