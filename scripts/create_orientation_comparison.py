"""Render two top-view netlist-derived ratsnests; not PCB routing."""
from pathlib import Path
import re, csv, math
import xml.etree.ElementTree as ET
from html import escape
from layout_positions import c65_position
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hardware/layout'
base=(OUT/'placement_a.svg').read_text()
coords={}
def pair(ref,x,y,p):
 coords[(ref,'1')]=(x,y);coords[(ref,'2')]=(x+p,y)
for ref,x,y in [('R1',6,14),('R2',18,14),('R3',6,20),('R4',18,20),('R5',6,40),('R6',18,40),('R7',6,45)]:pair(ref,x,y,7.62)
for ref,x,y,p in [('C1',29,14,2.5),('C2',37,14,2.5),('C3',35,20,5),('JP1',29,40,2.54),('JP2',36,40,2.54)]:pair(ref,x,y,p)
for i in range(17):coords[(f'TP{i+1}','1')]=(18+i%9*2.54,44+i//9*4)
s=(ROOT/'hardware/footprints/Dumper.pretty/MegaPro86_FHU.kicad_mod').read_text()
for n,x,y in re.findall(r'\(pad "([^"]+)" thru_hole circle \(at ([\d.]+) ([\d.]+)\)',s):coords[('U1',n)]=(float(x)+43.5,float(y)+11)
xs=[0,2.5,5,7.5]+[15+i*2.5 for i in range(23)]+[77.5,80,82.5,85]
tree=ET.parse(ROOT/'hardware/schematic/reports/netlist.xml')
pins=list(csv.DictReader((ROOT/'hardware/pinmap.csv').open()))
colors={'power':'#b42424','address':'#2167c4','data':'#00816c','control':'#993db3'}
metrics=[]
original_coords = coords.copy()
for variant in ('A','B','C','C65'):
 source_coords = {key: c65_position(key[0],x,y) for key,(x,y) in original_coords.items()} if variant=='C65' else original_coords
 coords = {key: (x+(-42 if key[0]=='U1' else 56), y+(13 if variant=='C65' else 0)) if variant in ('C','C65') else (x,y) for key,(x,y) in source_coords.items()}
 for i,x in enumerate(xs):
  for num,y in [(i+1,7.5),(i+32,2.5)]:
   coords[('J1',str(num))]=(7.5+x,y) if variant!='B' else (92.5-x,10-y)
 edges=[];nets_count=0
 for net in tree.findall('./nets/net'):
  nodes=[(n.get('ref'),n.get('pin')) for n in net.findall('node')]
  if len(nodes)<2:continue
  assert all(n in coords for n in nodes),nodes
  name=net.get('name').removeprefix('/')
  category='power' if name in ('+5V','GND') else 'address' if re.fullmatch('CART_A[0-9]+',name) else 'data' if re.fullmatch('CART_D[0-9]+',name) else 'control'
  # J1-centred star makes slot orientation influence easy to compare.
  nodes.sort(key=lambda n:(n[0]!='J1',n))
  root=nodes[0];nets_count+=1
  for node in nodes[1:]:
   x,y=coords[root];xx,yy=coords[node]
   edges.append(f'<line x1="{x}" y1="{y}" x2="{xx}" y2="{yy}" stroke="{colors[category]}" stroke-width="0.15" opacity="0.65"><title>{escape(name)}: {root} - {node}</title></line>')
 drawing=(OUT/('placement_c65.svg' if variant=='C65' else 'placement_c.svg')).read_text() if variant in ('C','C65') else base
 title=variant+' / MEGA LEFT - PARTS RIGHT' if variant in ('C','C65') else f'{variant} / SAME PLACEMENT'
 out=drawing.replace('SFC ROM DUMPER / PLACEMENT '+('C' if variant in ('C','C65') else 'A'), 'ORIENTATION '+title)
 out=out.replace('J1  /  96 x 9 mm  /  PIN ORIENTATION TBD', 'LABEL FACE: '+('TOWARD MEGA (DOWN)' if variant!='B' else 'TOWARD BOARD OUTSIDE (UP)'))
 # Lines overlay bodies, then redraw endpoint rings and text for readability.
 extra=['<g>']+edges
 for ref,pin in coords:
  if ref=='J1':
   x,y=coords[(ref,pin)]
   extra.append(f'<circle cx="{x}" cy="{y}" r="0.4" fill="white" stroke="#333" stroke-width="0.1"/>')
 for pin in ('1','5','27','31','32','36','58','62'):
  x,y=coords[('J1',pin)]
  extra.append(f'<text x="{x}" y="{y-1.1}" text-anchor="middle" font-size="0.95" fill="white">{pin}</text>')
 extra.append('<rect x="-1" y="56" width="105" height="20" fill="#f8fafc"/>')
 for i,(cat,color) in enumerate(colors.items()):extra.append(f'<text x="{i*25}" y="59" font-size="1.8" fill="{color}">{cat.upper()}</text>')
 extra.append('<text x="0" y="63" font-size="1.65">Straight connections only; crossings are NOT junctions. JP1/JP2 remain open.</text>')
 extra.append('<text x="0" y="67" font-size="1.65">Same component locations; J1 assignment rotated 180 degrees in B.</text>')
 extra.append('<text x="0" y="71" font-size="1.65">Cartridge clearance / USB access unverified. NOT FOR MANUFACTURE.</text></g>')
 if variant in ('C','C65'):
  extra=[e.replace('Same component locations; J1 assignment rotated 180 degrees in B.', 'J1 same as A; U1 translated left 42 mm; R/C/JP/TP translated right 56 mm.') for e in extra]
 if variant=='C65':
  extra=[e.replace('y="56"','y="71"').replace('y="59"','y="74"').replace('y="63"','y="78"').replace('y="67"','y="82"').replace('y="71" font-size','y="86" font-size').replace('J1 same as A; U1 translated left 42 mm; R/C/JP/TP translated right 56 mm.', 'C65: compact R5-R7 / JP / TP toward R3-R4-C3. Cartridge extent approximate.') for e in extra]
 out=out.replace('</svg>',''.join(extra)+'</svg>')
 (OUT/f'orientation_{variant.lower()}.svg').write_text(out)
 total=sum(math.dist(coords[('J1',p['slot_pin'])],coords[('U1',p['mega_pin'])]) for p in pins if p['connection']=='gpio')
 metrics.append(f'{variant}: {nets_count} connected nets, {len(edges)} straight segments; sum of 35 direct GPIO distances = {total:.1f} mm')
(OUT/'orientation_metrics.txt').write_text('\n'.join(metrics)+'\n')
print('\n'.join(metrics))
