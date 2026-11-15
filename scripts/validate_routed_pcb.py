"""Validate routed-board invariants in addition to KiCad DRC/parity."""
import collections
import json
import math
import hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import pcbnew as p

ROOT=Path(__file__).resolve().parents[1]
project=json.loads((ROOT/'hardware/schematic/sfc_dumper.kicad_pro').read_text())
rules=project['board']['design_settings']['rules']
assert rules['min_clearance']==.2 and rules['min_track_width']==.2
assert rules['min_via_diameter']==.6 and rules['min_via_annular_width']==.15
assert rules['min_copper_edge_clearance']==.5
b=p.LoadBoard(str(ROOT/'hardware/schematic/sfc_dumper.kicad_pcb'))
tree=ET.parse(ROOT/'hardware/schematic/reports/netlist.xml')
fps={f.GetReference():f for f in b.GetFootprints()}
assert len(fps)==35 and b.GetCopperLayerCount()==4
pads={(f.GetReference(),q.GetNumber()):q for f in fps.values() for q in f.Pads()}
for net in tree.findall('./nets/net'):
    for n in net.findall('node'):
        assert pads[n.get('ref'),n.get('pin')].GetNetname()==net.get('name')
for ref in ('JP1','JP2'):
    assert pads[ref,'1'].GetNetCode()!=pads[ref,'2'].GetNetCode()
for ref,expected in zip(('H1','H2','H3','H4'),((5,5),(95,5),(5,80),(95,80))):
    q=pads[ref,''];point=q.GetPosition()
    assert (p.ToMM(point.x),p.ToMM(point.y))==expected
    assert abs(p.ToMM(q.GetDrillSize().x)-3.2)<1e-6
    assert q.GetAttribute()==p.PAD_ATTRIB_NPTH
lengths=collections.defaultdict(float);widths=collections.Counter();layers=collections.Counter()
vias=[]
for t in b.GetTracks():
    assert not t.GetNetname().startswith('unconnected-'), t.GetNetname()
    if isinstance(t,p.PCB_VIA):
        assert abs(p.ToMM(t.GetWidth(p.F_Cu))-.6)<1e-6
        assert abs(p.ToMM(t.GetDrillValue())-.3)<1e-6
        vias.append(t);continue
    assert t.GetLayer() in (p.F_Cu,p.B_Cu)
    lower=.5 if t.GetNetname() in ('/+5V','/GND') else .2
    assert p.ToMM(t.GetWidth())>=lower-1e-6
    lengths[t.GetNetname()]+=p.ToMM(t.GetLength())
    widths[round(p.ToMM(t.GetWidth()),4)]+=1
    layers[b.GetLayerName(t.GetLayer())]+=1
planes=[z for z in b.Zones() if not z.GetIsRuleArea()]
assert len(planes)==2
assert {z.GetLayer() for z in planes}=={p.In1_Cu,p.In2_Cu}
assert all(z.GetNetname()=='/GND' and z.GetIslandRemovalMode()==p.ISLAND_REMOVAL_MODE_ALWAYS for z in planes)
keepouts=[z for z in b.Zones() if z.GetIsRuleArea()]
assert len(keepouts)==4
assert all(z.GetDoNotAllowTracks() and z.GetDoNotAllowVias() and z.GetDoNotAllowZoneFills() for z in keepouts)
ground_points=[q.GetPosition() for q in pads.values() if q.GetNetname()=='/GND']
ground_points += [v.GetPosition() for v in vias if v.GetNetname()=='/GND']
def distance(a,c):return math.hypot(p.ToMM(a.x-c.x),p.ToMM(a.y-c.y))
max_return=max(min(distance(v.GetPosition(),g) for g in ground_points) for v in vias if v.GetNetname()!='/GND')
assert max_return<=2.501
drc=json.loads((ROOT/'hardware/schematic/reports/routed_drc.json').read_text())
assert all(not drc[k] for k in ('violations','unconnected_items','schematic_parity'))
report={'footprints':len(fps),'copper_layers':4,'track_segments_by_layer':dict(layers),
        'segment_widths_mm':dict(widths),'vias_total':len(vias),
        'gnd_stitching_vias':sum(v.GetNetname()=='/GND' for v in vias),
        'max_transition_to_gnd_connection_mm':round(max_return,3),
        'total_track_length_mm':round(sum(lengths.values()),2),
        'per_net_total_track_length_mm':{k:round(v,2) for k,v in sorted(lengths.items())},
        'notes':'Lengths sum all track branches, excluding vias/planes; not pin-to-pin propagation lengths.',
        'drc_violations':0,'unconnected_items':0,'schematic_parity_issues':0}
report['board_sha256']=hashlib.sha256((ROOT/'hardware/schematic/sfc_dumper.kicad_pcb').read_bytes()).hexdigest()
report['project_sha256']=hashlib.sha256((ROOT/'hardware/schematic/sfc_dumper.kicad_pro').read_bytes()).hexdigest()
(ROOT/'hardware/schematic/reports/routing_summary.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='per_net_total_track_length_mm'},indent=2))
