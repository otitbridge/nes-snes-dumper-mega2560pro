"""Export the current PCB placement, without rebuilding or changing the board."""
from pathlib import Path
from html import escape
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]
b=p.LoadBoard(str(ROOT/'hardware/fc_sfc/fc_sfc_dumper.kicad_pcb'))
def mm(v):return p.ToMM(v.x),p.ToMM(v.y)
out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-7 -10 114 119" width="912" height="952">',
 '<rect x="-7" y="-10" width="114" height="119" fill="white"/>',
 '<rect x="0" y="0" width="100" height="100" fill="#eef7f1" stroke="#234" stroke-width=".3"/>']
def text(x,y,t,size=1):
 out.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" dominant-baseline="central" font-family="sans-serif">{escape(t)}</text>')
text(50,-6,'C100 / 51 CIRCUIT PARTS + 4 MOUNTS + 120 PROTOTYPING PADS',1.8)
text(50,-2,'FC label +Y / SFC side; center spacing 15 mm',1.7)
# Cartridge rear projection boundary, nominal; capacitors remain above this line.
out.append('<path d="M9,6.7 H91" stroke="#b75" stroke-width=".12" stroke-dasharray=".6,.6" fill="none"/>')
for f in sorted(b.GetFootprints(),key=lambda f:f.GetReference()):
 ref=f.GetReference()
 for g in f.GraphicalItems():
  if isinstance(g,p.PCB_SHAPE) and g.GetShape()==p.SHAPE_T_RECT and g.GetLayer() in [p.F_Fab,p.F_CrtYd]:
   x,y=mm(g.GetStart());xx,yy=mm(g.GetEnd());color='#aaa' if g.GetLayer()==p.F_CrtYd else '#456'
   out.append(f'<rect x="{min(x,xx)}" y="{min(y,yy)}" width="{abs(xx-x)}" height="{abs(yy-y)}" fill="none" stroke="{color}" stroke-width=".15"/>')
  if isinstance(g,p.PCB_SHAPE) and g.GetShape()==p.SHAPE_T_CIRCLE and g.GetLayer() in [p.F_Fab,p.F_CrtYd]:
   x,y=mm(g.GetCenter());r=p.ToMM(g.GetRadius())
   color='#aaa' if g.GetLayer()==p.F_CrtYd else '#456'
   out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{color}" stroke-width=".15"/>')
  if isinstance(g,p.PCB_TEXT) and g.GetLayer()==p.F_SilkS and g.GetText()=='+':
   text(*mm(g.GetPosition()),'+')
 if ref.startswith('H'):
  x,y=mm(f.GetPosition());out.append(f'<circle cx="{x}" cy="{y}" r="4" fill="none" stroke="#c90" stroke-width=".2"/>')
 for a in f.Pads():
  x,y=mm(a.GetPosition());r=p.ToMM(a.GetSize().x)/2;dr=p.ToMM(a.GetDrillSize().x)/2
  out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#b88b34"/><circle cx="{x}" cy="{y}" r="{dr}" fill="white"/>')
 if f.Reference().IsVisible():
  x,y=mm(f.Reference().GetPosition());text(x,y,ref,p.ToMM(f.Reference().GetTextSize().y))
qr_shapes=[g for g in b.GetDrawings() if isinstance(g,p.PCB_SHAPE)
           and g.GetLayer()==p.F_SilkS and g.GetShape()==p.SHAPE_T_RECT]
if qr_shapes:
 corners=[mm(v) for g in qr_shapes for v in (g.GetStart(),g.GetEnd())]
 left=min(x for x,y in corners);top=min(y for x,y in corners)
 right=max(x for x,y in corners);bottom=max(y for x,y in corners)
 out.append(f'<rect x="{left}" y="{top}" width="{right-left}" height="{bottom-top}" fill="#234"/>')
for g in b.GetDrawings():
 if isinstance(g,p.PCB_SHAPE) and g.GetLayer()==p.F_SilkS and g.GetShape()==p.SHAPE_T_RECT:
  x,y=mm(g.GetStart());xx,yy=mm(g.GetEnd())
  out.append(f'<rect x="{min(x,xx)}" y="{min(y,yy)}" width="{abs(xx-x)}" height="{abs(yy-y)}" fill="#eef7f1"/>')
 elif isinstance(g,p.PCB_TEXT) and g.GetLayer()==p.F_SilkS:
  x,y=mm(g.GetPosition())
  out.append(f'<text x="{x}" y="{y}" font-size="1" fill="#234" font-family="sans-serif">{escape(g.GetText())}</text>')
text(50,104,'Dashed: FC rear shell edge y=6.7 / text is schematic, see silk export',1.3)
out.append('</svg>')
(ROOT/'hardware/layout/fc_sfc_c100.svg').write_text('\n'.join(out)+'\n')
print('Exported current PCB placement; board unchanged')
