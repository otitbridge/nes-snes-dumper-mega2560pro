"""Set C100 routing rules and GND zones without placing tracks or vias. KiCad Python."""
from pathlib import Path
import json,copy
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]
PCB=ROOT/'hardware/fc_sfc/fc_sfc_dumper.kicad_pcb'
PRO=PCB.with_suffix('.kicad_pro')
b=p.LoadBoard(str(PCB));assert not list(b.GetTracks()),'Refuse to reconfigure routed board'
before={(f.GetReference(),a.GetNumber()):(a.GetNetname(),a.GetPosition().x,a.GetPosition().y) for f in b.GetFootprints() for a in f.Pads()}
project=json.loads(PRO.read_text());d=project['board']['design_settings']
d['rules'].update(min_clearance=.2,min_track_width=.2,min_via_diameter=.6,min_via_annular_width=.15,min_through_hole_diameter=.3,min_hole_clearance=.3,min_hole_to_hole=.45,min_copper_edge_clearance=.5,min_silk_clearance=.15,min_text_height=1.0,min_text_thickness=.15,min_resolved_spokes=2)
d['defaults']['zones'].update(min_clearance=.2,min_thickness=.2,thermal_relief_gap=.25,thermal_relief_spoke_width=.3)
d['track_widths']=[.2,.25,.5,.8];d['via_dimensions']=[{'diameter':.6,'drill':.3}]
base=project['net_settings']['classes'][0];base.update(name='Default',clearance=.2,track_width=.2,via_diameter=.6,via_drill=.3)
power=copy.deepcopy(base);power.update(name='Power',track_width=.5,priority=0)
project['net_settings']['classes']=[base,power]
project['net_settings']['netclass_patterns']=[{'netclass':'Power','pattern':'/+5V'},{'netclass':'Power','pattern':'/GND'}]
existing={z.GetLayer():z for z in b.Zones() if not z.GetIsRuleArea()}
for layer in [p.In1_Cu,p.In2_Cu]:
 z=existing.get(layer)
 new_zone=z is None
 if new_zone:z=p.ZONE(b)
 z.SetLayer(layer);z.SetNet(b.FindNet('/GND'));z.SetLocalClearance(p.FromMM(.2));z.SetPadConnection(p.ZONE_CONNECTION_THERMAL)
 z.SetThermalReliefGap(p.FromMM(.25));z.SetThermalReliefSpokeWidth(p.FromMM(.3));z.SetMinThickness(p.FromMM(.2));z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS)
 if new_zone:
  z.Outline().NewOutline()
  for x,y in [(.5,.5),(99.5,.5),(99.5,99.5),(.5,99.5)]:z.Outline().Append(p.FromMM(x),p.FromMM(y))
  b.Add(z)
# Improve actual silkscreen text to published manufacturing recommendation.
for f in b.GetFootprints():
 for item in [f.Reference(),*list(f.GraphicalItems())]:
  if isinstance(item,p.PCB_TEXT) and item.GetLayer()==p.F_SilkS:
   item.SetTextSize(p.VECTOR2I(p.FromMM(1),p.FromMM(1)));item.SetTextThickness(p.FromMM(.15))
 # Stagger dense TP references without moving their pads.
 ref=f.GetReference()
 if ref.startswith('TP') and 10<=int(ref[2:])<=17:
  f.Reference().SetPosition(p.VECTOR2I(f.GetPosition().x,p.FromMM(76 if int(ref[2:])%2==0 else 80)))
 if ref=='H1':f.Reference().SetPosition(p.VECTOR2I(p.FromMM(5),p.FromMM(10)))
p.SaveBoard(str(PCB),b)
PRO.write_text(json.dumps(project,indent=2)+'\n')
PCB.with_suffix('.kicad_dru').write_text('''(version 1)
(rule "Outer signal layers only"
 (layer inner)
 (condition "A.Type == 'Track'")
 (constraint disallow track))
(rule "Power track minimum"
 (condition "A.Type == 'Track' && (A.NetName == '/+5V' || A.NetName == '/GND')")
 (constraint track_width (min 0.5mm)))
''')
loaded=p.LoadBoard(str(PCB));after={(f.GetReference(),a.GetNumber()):(a.GetNetname(),a.GetPosition().x,a.GetPosition().y) for f in loaded.GetFootprints() for a in f.Pads()}
assert before==after and not list(loaded.GetTracks())
assert len([z for z in loaded.Zones() if not z.GetIsRuleArea()])==2
print('PASS: pads/nets unchanged; two inner GND zones configured; no tracks/vias; project rules saved')
