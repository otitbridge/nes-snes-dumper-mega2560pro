"""Prepare/import/fill routing using KiCad bundled Python; never regenerate placement."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import math
import pcbnew as p

ROOT=Path(__file__).resolve().parents[1]
PCB=ROOT/'hardware/schematic/sfc_dumper.kicad_pcb'
PROJECT=PCB.with_suffix('.kicad_pro')
# SaveBoard may write the temporary input project's defaults beside the output.
# Preserve the reviewed project rules when importing from hardware/routing.
project_bytes=PROJECT.read_bytes()
WORK=ROOT/'hardware/routing'
WORK.mkdir(exist_ok=True)
def pos(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))

mode=sys.argv[1]
if mode=='prepare':
    b=p.LoadBoard(str(PCB))
    assert not list(b.GetTracks()), 'Refuse to overwrite routed board'
    p.SaveBoard(str(WORK/'placement_before_routing.kicad_pcb'),b)
    parts={fp.GetReference():fp for fp in b.GetFootprints()}
    # Stay outside the cartridge projection (ends at y=27) and U1 courtyard.
    for ref,xy in {'C1':(77.5,29),'C2':(84,29)}.items():
        parts[ref].SetPosition(pos(*xy))
    for layer in (p.In1_Cu,p.In2_Cu):
        z=p.ZONE(b);z.SetLayer(layer)
        z.SetNet(b.FindNet('/GND'))
        z.SetLocalClearance(p.FromMM(.2))
        z.SetPadConnection(p.ZONE_CONNECTION_THERMAL)
        z.SetThermalReliefGap(p.FromMM(.25))
        z.SetThermalReliefSpokeWidth(p.FromMM(.3))
        z.SetMinThickness(p.FromMM(.2))
        z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
        z.Outline().NewOutline()
        for x,y in ((.5,.5),(99.5,.5),(99.5,84.5),(.5,84.5)):
            v=pos(x,y);z.Outline().Append(v.x,v.y)
        b.Add(z)
    p.ZONE_FILLER(b).Fill(b.Zones())
    p.SaveBoard(str(WORK/'prepared.kicad_pcb'),b)
    assert p.ExportSpecctraDSN(b,str(WORK/'sfc_dumper.dsn'))
    print('Prepared capacitors and two GND planes; exported DSN')
elif mode=='import':
    b=p.LoadBoard(str(WORK/'prepared.kicad_pcb'))
    assert p.ImportSpecctraSES(b,str(WORK/'sfc_dumper.ses'))
    p.ZONE_FILLER(b).Fill(b.Zones())
    p.SaveBoard(str(PCB),b)
    print('Imported routing and refilled planes')
elif mode=='finish':
    b=p.LoadBoard(str(PCB))
    components={c.get('ref'):c for c in ET.parse(ROOT/'hardware/schematic/reports/netlist.xml').findall('./components/comp')}
    for fp in b.GetFootprints():
        if fp.GetReference() not in components: continue
        c=components[fp.GetReference()]
        lib,name=c.findtext('footprint').split(':',1)
        fp.SetFPID(p.LIB_ID(lib,name))
        for field in c.findall('./fields/field'):
            if field.get('name') in ('Footprint','Datasheet','Description'): continue
            fp.SetField(field.get('name'),field.text or '')
            fp.GetField(field.get('name')).SetVisible(False)
            fp.GetField(field.get('name')).SetLayer(p.F_Fab)
        fp.SetExcludedFromBOM(fp.GetReference().startswith(('JP','TP')))
    adjusted=0
    for t in b.GetTracks():
        minimum=.5 if t.GetNetname() in ('/+5V','/GND') else .2
        if not isinstance(t,p.PCB_VIA) and t.GetWidth()<p.FromMM(minimum):
            t.SetWidth(p.FromMM(minimum));adjusted+=1
    p.ZONE_FILLER(b).Fill(b.Zones())
    p.SaveBoard(str(PCB),b)
    print('Synchronized fields and adjusted',adjusted,'neckdown segments to signal >=0.20 / power >=0.50 mm')
elif mode=='stitch':
    b=p.LoadBoard(str(PCB))
    def xy(v): return p.ToMM(v.x),p.ToMM(v.y)
    def distance_to_segment(q,a,c):
        dx,dy=c[0]-a[0],c[1]-a[1]
        f=max(0,min(1,((q[0]-a[0])*dx+(q[1]-a[1])*dy)/(dx*dx+dy*dy))) if dx or dy else 0
        return math.dist(q,(a[0]+f*dx,a[1]+f*dy))
    pads=[pad for fp in b.GetFootprints() for pad in fp.Pads()]
    tracks=list(b.GetTracks())
    grounds=[xy(pad.GetPosition()) for pad in pads if pad.GetNetname()=='/GND']
    grounds += [xy(t.GetPosition()) for t in tracks if isinstance(t,p.PCB_VIA) and t.GetNetname()=='/GND']
    def free(q):
        if not (.85<q[0]<99.15 and .85<q[1]<84.15): return False
        if any(math.dist(q,h)<4.55 for h in ((5,5),(95,5),(5,80),(95,80))): return False
        for pad in pads:
            if math.dist(q,xy(pad.GetPosition())) < .51+max(xy(pad.GetSize()))/2: return False
        for t in tracks:
            if isinstance(t,p.PCB_VIA):
                if math.dist(q,xy(t.GetPosition()))<.51+p.ToMM(t.GetWidth(p.F_Cu))/2: return False
            elif distance_to_segment(q,xy(t.GetStart()),xy(t.GetEnd())) < .51+p.ToMM(t.GetWidth())/2: return False
        return True
    added=[];skipped=[]
    for t in list(tracks):
        if not isinstance(t,p.PCB_VIA) or t.GetNetname()=='/GND':continue
        center=xy(t.GetPosition())
        if any(math.dist(center,g)<=2.5 for g in grounds):continue
        candidates=[(center[0]+r*math.cos(i*math.pi/8),center[1]+r*math.sin(i*math.pi/8)) for r in (.9,1.3,1.8,2.4) for i in range(16)]
        q=next((q for q in candidates if free(q)),None)
        if q is None: skipped.append(center);continue
        v=p.PCB_VIA(b);v.SetPosition(pos(*q));v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3))
        v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(b.FindNet('/GND'));b.Add(v)
        tracks.append(v);grounds.append(q);added.append(q)
    p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard(str(PCB),b)
    print('Added GND stitching vias:',len(added),'No close candidate:',skipped)
else:
    raise SystemExit('Use prepare, import, finish or stitch')
PROJECT.write_bytes(project_bytes)
