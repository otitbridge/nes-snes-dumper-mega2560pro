"""Dimensioned envelope study, not validated cartridge clearance."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
items=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="700" viewBox="0 0 340 198" font-family="Arial,sans-serif">','<rect width="340" height="198" fill="#f8fafc"/>','<text x="10" y="12" font-size="6">C layout / depth alternatives / TOP VIEW</text>']
for i,h in enumerate((60,65,70)):
 x=10+i*110;y=32;delta=h-52
 def rect(xx,yy,w,hh,fill,stroke='#334155'):
  items.append(f'<rect x="{x+xx}" y="{y+yy}" width="{w}" height="{hh}" fill="{fill}" stroke="{stroke}" stroke-width="0.3"/>')
 def text(xx,yy,t,size=3):items.append(f'<text x="{x+xx}" y="{y+yy}" font-size="{size}" fill="#172b4d">{t}</text>')
 text(0,-6,f'100 x {h} mm',5)
 rect(0,0,100,h,'#e4f3eb')
 rect(2,.5,96,9,'#334155')
 items.append(f'<text x="{x+30}" y="{y+6}" font-size="3" fill="white">J1 / LABEL DOWN</text>')
 rect(1,9.5,98,.5+delta,'#fff1cf','#c18c25')
 text(3,9.5+delta/2,f'Free strip {delta+.5:.1f} mm',2.8)
 rect(1,10+delta,55.5,40,'#dce8fa','#40689a')
 text(8,29+delta,'Mega + sockets',3.5)
 rect(60,11+delta,36,38,'#f0d3ad')
 text(63,25+delta,'R / C / TP / JP',3)
 text(0,h+7,f'Assembly shift: +{delta} mm')
 text(0,h+13,f'Slot-to-socket gap: {delta+1.44:.2f} mm')
 text(0,h+19,'Bottom courtyard margin: 2 mm')
items.extend(['<text x="10" y="145" font-size="4">Yellow: reserved strip, NOT the measured cartridge outline.</text>', '<text x="10" y="154" font-size="4">Whole lower assembly moves away from slot; USB remains on left.</text>', '<text x="10" y="163" font-size="4">Cartridge overhang and handling margin remain unknown. No collision-free claim.</text>', '<text x="10" y="177" font-size="4" fill="#ad3030">PROPOSALS ONLY / 4 LAYERS / NO ROUTING OR MOUNTING DESIGN</text>','</svg>'])
(ROOT/'hardware/layout/clearance_options.svg').write_text('\n'.join(items)+'\n')
