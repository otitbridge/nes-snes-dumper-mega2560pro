"""Concept placement only: no net routing, no fabrication data."""
from pathlib import Path
import re
import sys
from layout_positions import c65_position
DEPTH65 = "--depth65" in sys.argv
VARIANT_C = "--variant-c" in sys.argv or DEPTH65
YSHIFT = 0
SHIFT = 0
from html import escape
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hardware/layout'
parts=[]
def rect(x,y,w,h,fill,stroke='#334155',dash=''):
 x += SHIFT
 y += YSHIFT
 parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="0.18" '+(f'stroke-dasharray="{dash}"' if dash else '')+'/>')
def text(x,y,t,size=1.5,color='#172b4d',anchor='start'):
 x += SHIFT
 y += YSHIFT
 parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(t)}</text>')
def hole(x,y,d=.8,land=1.8):
 x += SHIFT
 y += YSHIFT
 parts.append(f'<circle cx="{x}" cy="{y}" r="{land/2}" fill="#c78830"/><circle cx="{x}" cy="{y}" r="{d/2}" fill="white"/>')
rect(-12,-13,124,110 if DEPTH65 else 90,'#f8fafc','none')
text(0,-7,'SFC ROM DUMPER / PLACEMENT C' if VARIANT_C else 'SFC ROM DUMPER / PLACEMENT A',3)
text(0,-3,('100 x 65' if DEPTH65 else '100 x 50')+' mm / 4 layers / TOP VIEW / PROVISIONAL',1.8)
rect(0,0,100,65 if DEPTH65 else 50,'#e4f3eb','#16734b')
# Slot body: confirmed mechanical geometry, numbering deliberately omitted.
rect(2,.5,96,9,'#344250')
xs=[0,2.5,5,7.5]+[15+2.5*i for i in range(23)]+[77.5,80,82.5,85]
for x in xs:
 for y in (2.5,7.5):hole(7.5+x,y,.762,1.5)
text(50,5.65,'J1  /  96 x 9 mm  /  PIN ORIENTATION TBD',1.8,'white','middle')
if DEPTH65:
 rect(0,9.5,100,7.5,'#ffe2d6','#d46835','0.8 0.5')
 text(50,15,'LABEL-SIDE ENVELOPE: centreline + 12 mm',1.65,'#913d19','middle')
 text(2,21,'6 mm to U1 courtyard',1.6)
YSHIFT = 13 if DEPTH65 else 0
# Actual U1 footprint pads, offset without rotation.
SHIFT = -42 if VARIANT_C else 0
rect(43,10,55.5,40,'none','#be42a0','0.8 0.5')
rect(44.305,11.55,53,37,'#dce8fa','#40689a')
for x,y,w,h in [(43.885,43.96,53.84,5.2),(56.585,10.94,41.14,5.2),(92.335,15.83,5.2,8.12)]:
 rect(x,y,w,h,'#8ca4ba')
s=(ROOT/'hardware/footprints/Dumper.pretty/MegaPro86_FHU.kicad_mod').read_text()
for name,x,y in re.findall(r'\(pad "([^"]+)" thru_hole circle \(at ([\d.]+) ([\d.]+)\)',s):
 hole(float(x)+43.5,float(y)+11,1.02 if name not in {'MISO','MOSI','SCK','5V2','GND4','RST2'} else 1.016)
text(69,29,'U1  Mega TYPE-C',2.4,anchor='middle')
text(69,32,'53 x 37 mm assumed body',1.5,anchor='middle')
text(69,35,'86 pads / ICSP socket DNP',1.5,anchor='middle')
# Cable approach depends on the translated module position.
SHIFT = 0
if VARIANT_C:
 rect(-10,25,12,10,'#fff4d6','#c18c25','1 0.7')
 text(-9,29,'USB',1.6)
 text(-9,32,'access',1.3)
else:
 rect(0,25,44,10,'#fff4d6','#c18c25','1 0.7')
 text(22,29,'USB cable access',1.8,anchor='middle')
 text(22,32,'direction / plug envelope TBD',1.4,anchor='middle')
SHIFT = 56 if VARIANT_C else 0
# R pitch is only a placement allowance, not an assigned footprint.
for ref,x,y in [('R1',6,14),('R2',18,14),('R3',6,20),('R4',18,20),('R5',6,40),('R6',18,40),('R7',6,45)]:
 if DEPTH65: x,y=c65_position(ref,x,y)
 hole(x,y);hole(x+7.62,y)
 rect(x+2.16,y-.9,3.3,1.8,'#f0d3ad')
 text(x+3.81,y-1.5,ref,1.4,anchor='middle')
for ref,x,y,pitch,l,w in [('C1',29,14,2.5,5,2.5),('C2',37,14,2.5,5,2.5),('C3',35,20,5,5.5,3.15)]:
 rect(x+(pitch-l)/2,y-w/2,l,w,'#bcd9f5')
 hole(x,y);hole(x+pitch,y)
 text(x+pitch/2,y-w/2-.5,ref,1.4,anchor='middle')
for ref,x,y in [('JP1',29,40),('JP2',36,40)]:
 if DEPTH65: x,y=c65_position(ref,x,y)
 hole(x,y,1);hole(x+2.54,y,1)
 text(x+1.27,y-1.6,ref,1.4,anchor='middle')
for i in range(17):
 x=18+(i%9)*2.54;y=44+(i//9)*4
 if DEPTH65: x,y=c65_position(f'TP{i+1}',x,y)
 hole(x,y,.8,1.6)
 text(x,y-1.1,str(i+1),.95,anchor='middle')
text(30,34 if DEPTH65 else 42,'TP1-17',1.2,anchor='middle')
SHIFT = 0
YSHIFT = 15 if DEPTH65 else 0
text(50,54,'100 mm',2,anchor='middle')
text(102,26,'65' if DEPTH65 else '50',2)
text(0,59,'J1: mechanical holes only; pin mapping and cartridge envelope unverified.',1.65)
text(0,63,'R / TP: provisional spacing. C positions require power-pin mapping review.',1.65)
text(0,67,'Magenta: U1 courtyard. Amber: proposed USB access. No mounting holes yet.',1.65)
text(0,71,'NOT ROUTED / NOT FOR MANUFACTURE / underside support still required.',1.65,'#a33333')
OUT.mkdir(exist_ok=True)
(OUT/('placement_c65.svg' if DEPTH65 else 'placement_c.svg' if VARIANT_C else 'placement_a.svg')).write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1200" viewBox="-12 -13 124 124" font-family="Arial,sans-serif">'+''.join(parts)+'</svg>\n')
