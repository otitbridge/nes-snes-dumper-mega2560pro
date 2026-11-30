"""FC60 footprint from user measurements, 2026-11-29; top view, label +Y."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
NAME = 'FC60_Label_PosY'

def generate():
    lines = [f'(footprint "{NAME}" (version 20241229) (generator "pcbnew") (layer "F.Cu")',
             '(attr through_hole)',
             '(descr "User measured FC60; label +Y; 1/31 at -X; body transverse centering user confirmed")',
             '(fp_text reference "REF**" (at 0 -6.5) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
             f'(fp_text value "{NAME}" (at 0 8) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    for a,b,layer in [(41.65,4.65,'F.Fab'),(42.15,5.15,'F.CrtYd')]:
        lines.append(f'(fp_rect (start {-a} {-b}) (end {a} {b}) (stroke (width 0.05) (type default)) (fill none) (layer "{layer}"))')
    pads=[]
    for i in range(30):
        x=round(-36.83+i*2.54,4)
        for n,y in [(i+1,2.54),(i+31,-2.54)]:
            lines.append(f'(pad "{n}" thru_hole circle (at {x} {y}) (size 1.524 1.524) (drill 0.762) (layers "*.Cu" "*.Mask"))')
            pads.append((n,x,y))
    for label,x,y in [('1',-36.83,6.5),('30',36.83,6.5),('31',-36.83,-6.5),('60',36.83,-6.5),('LABEL +Y',0,6.5)]:
        lines.append(f'(fp_text user "{label}" (at {x} {y}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    (ROOT/f'hardware/footprints/Dumper.pretty/{NAME}.kicad_mod').write_text('\n'.join(lines)+')\n')
    svg=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-46 -13 92 30" width="1104" height="360">',
         '<rect x="-46" y="-13" width="92" height="30" fill="white"/>',
         '<g fill="none" stroke-width="0.12"><rect x="-41.65" y="-4.65" width="83.3" height="9.3" stroke="black"/>',
         '<rect x="-42.15" y="-5.15" width="84.3" height="10.3" stroke="gray" stroke-dasharray="0.5 0.5"/></g>']
    for n,x,y in pads:
        svg += [f'<circle cx="{x}" cy="{y}" r="0.762" fill="#b98b38"/>',f'<circle cx="{x}" cy="{y}" r="0.381" fill="white"/>',f'<text x="{x}" y="{y+(-1.3 if y<0 else 2)}" font-size="0.85" text-anchor="middle">{n}</text>']
    for t,y in [('FC60 - TOP VIEW / LABEL +Y (BOTTOM OF DRAWING)',-10),('83.3 x 9.3 mm / pitch 2.54 / row 5.08 / drill 0.762',10),('Body short-axis centering user confirmed; PCB rotation not selected',13)]:
        svg.append(f'<text x="0" y="{y}" font-size="1.5" text-anchor="middle">{t}</text>')
    svg.append('</svg>')
    (ROOT/f'hardware/footprints/preview/{NAME}.svg').write_text('\n'.join(svg)+'\n')
if __name__=='__main__':generate()
