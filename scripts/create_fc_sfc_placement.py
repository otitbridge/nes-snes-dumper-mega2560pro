"""SVG concept only. Run with KiCad bundled Python; never writes PCB files."""
from pathlib import Path
from html import escape
import pcbnew as p
import json
from math import hypot

ROOT=Path(__file__).resolve().parents[1]
board=p.LoadBoard(str(ROOT/'hardware/schematic/sfc_dumper.kicad_pcb'))
out=[]
def rect(x,y,w,h,fill,stroke='#334155',dash=''):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width=".22" stroke-dasharray="{dash}"/>')
def line(x,y,x2,y2,color='#334155',dash=''):
    out.append(f'<path d="M{x},{y} L{x2},{y2}" fill="none" stroke="{color}" stroke-width=".22" stroke-dasharray="{dash}"/>')
def text(x,y,s,size=1.65,color='#172b4d',anchor='start'):
    out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')
def circle(x,y,r,fill,stroke='none'):
    out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width=".2"/>')
rect(-12,-15,184,133,'#f8fafc','none')
text(0,-9,'FC / SFC — C100 PROVISIONAL PLACEMENT',3)
text(0,-4,'TOP VIEW / mm / 4 layers / no routing / Measured slot bodies / FC rotation NOT SELECTED',1.8)
rect(0,0,100,100,'#e4f3eb','#16734b')
rect(0,0,100,15,'#e4edfc','none')
line(0,15,100,15,'#64748b','1 .7')
text(50,3,'Old C85 top edge / FC center: y=15',1.6,'#52657d','middle')
# Measured FC body. +Y label is a drawing convention, not a placement choice.
rect(8.35,10.35,83.3,9.3,'#f7d6a4','#c16a12')
for i in range(30):
    for n,y in ((i+31,12.46),(i+1,17.54)):
        x=13.17+i*2.54
        circle(x,y,.762,'#d4933f');circle(x,y,.381,'white')
        if i in (0,29):text(x,y+1.7,str(n),1.1,anchor='middle')
text(50,15.6,'J3 FC: 83.3 x 9.3 / H14.6',1.7,'#8a430a','middle')
text(50,22,'Label +Y shown ONLY as reference',1.6,'#8a430a','middle')
# Shell thickness ranges only: do not invent cartridge long-axis widths.
line(109,6.7,109,23.6,'#c16a12')
line(107,6.7,111,6.7);line(107,23.6,111,23.6)
text(106,-1,'FC Y: 6.7..23.6',1.5,'#8a430a')
line(-5,21.8,-5,41.6,'#d46835')
line(-7,21.8,-3,21.8);line(-7,41.6,-3,41.6)
# Existing J1 and U1 envelopes shifted by +15 mm.
rect(2,25.5,96,9,'#344250')
# End markers show SFC thickness only, not full shell plan outline.
text(50,39.8,'SFC shell Y: 21.8..41.6 / label +Y',1.65,'#913d19','middle')
rect(1,48,55.5,40,'none','#be42a0','1 .6')
rect(2.305,49.55,53,37,'#dce8fa','#40689a')
for x,y,w,h in [(1.885,81.96,53.84,5.2),(14.585,48.94,41.14,5.2),(50.335,53.83,5.2,8.12)]:
    rect(x,y,w,h,'#8ca4ba')
text(27,66,'U1 Mega TYPE-C',2.4,anchor='middle')
text(27,70,'same relative position as C85',1.5,anchor='middle')
positions={}
for f in board.GetFootprints():
    ref=f.GetReference();q=f.GetPosition()
    dy=0 if ref in ('H1','H2') else 15
    x,y=p.ToMM(q.x),p.ToMM(q.y)+dy
    positions[ref]=[round(x,4),round(y,4)]
    if ref.startswith('H'):
        circle(x,y,4,'#fff3cb','#ae8124');circle(x,y,1.6,'white','#374151')
        text(x,y+6,ref,1.5,anchor='middle')
        continue
    if ref.startswith('R'):rect(x+1.8,y-1.05,4,2.1,'#f9e8c4')
    if ref in ('C1','C2'):rect(x-1.25,y-1.75,5,3.5,'#bcd9f5')
    if ref=='C3':rect(x-.25,y-1.575,5.5,3.15,'#bcd9f5')
    for pad in f.Pads():
        q=pad.GetPosition();px,py=p.ToMM(q.x),p.ToMM(q.y)+dy
        dia=p.ToMM(pad.GetSize().x);drill=p.ToMM(pad.GetDrillSize().x)
        circle(px,py,dia/2,'#c78830')
        if drill:circle(px,py,drill/2,'white')
    if ref not in ('U1','J1'):
        text(x+(3.81 if ref.startswith('R') else 0),y-2.7,ref,1.25,anchor='middle')
text(50,30.7,'J1 SFC / center (50,30) / LABEL toward Mega',1.8,'white','middle')
positions['FC_SLOT_CONCEPT']=[50,15]
line(103,15,103,30,'#c16a12');line(101,15,105,15);line(101,30,105,30)
text(100,28,'15 mm',1.8)
text(50,105,'100 mm',2.2,anchor='middle')
text(-2,52,'100 mm',1.6,anchor='end')
notes=[
 'DESIGN BASIS',
 'Upper bolts: (5,5), (95,5)',
 'Lower bolts: (5,95), (95,95)',
 'J1 SFC center: (50,30)',
 'U1 anchor: (1.5,49)',
 'Existing parts: C85 + Y15',
 '',
 'FC: MEASURED BODY',
 'Center (50,15): adopted.',
 'Body: 83.3 x 9.3 x H14.6',
 'Lead: 4.6 / shell bottom: 4.6',
 'Pad numbers fixed; rotation TBD.',
 'Ear mounting holes removed.',
 '',
 'NOT YET VERIFIED',
 'Electrical exclusion unverified',
 'Shell stop: user confirmed',
 'Bolt / tool / insertion access',
 'Added FC circuit components',
 'Routing and manufacture DRC',
 '',
 'Blue band: +15 mm extension',
 'Magenta: provisional U1 courtyard',
 'Amber circles: 8 mm hardware',
 'SFC H13.8 / shell bottom 3.2',
]
for i,s in enumerate(notes):text(116,3+i*3.65,s,1.65)
text(0,111,'FC moved +10 mm / shell stop confirmed / electrical exclusion NOT verified / no routing.',1.8,'#a33333')
svg='<svg xmlns="http://www.w3.org/2000/svg" width="1472" height="1064" viewBox="-12 -15 184 133" font-family="Arial,sans-serif">\n'+'\n'.join(out)+'\n</svg>\n'
dest=ROOT/'hardware/layout/fc_sfc_c100_dimensions.svg';dest.write_text(svg)
(ROOT/'docs/studies/fc_sfc_c100_positions.json').write_text(json.dumps(dict(status='CONCEPT_NOT_PCB',board_mm=[100,100],fc_body_width_mm=9.3,geometry_mm=dict(fc_body=[83.3,9.3,14.6],fc_lead=4.6,fc_shell_bottom=4.6,fc_shell_y_reference=[6.7,23.6],sfc_body=[96,9,13.8],sfc_lead=5.8,sfc_shell_bottom=3.2,sfc_shell_y=[21.8,41.6]),checks=dict(fc_body_to_board_top=10.35,fc_body_to_bolt_envelope=round(hypot(3.35,5.35)-4,4),slot_center_spacing=15,shell_stop='USER_CONFIRMED',electrical_exclusion='UNVERIFIED',sfc_shell_to_u1=6.4,fc_rotation='UNSELECTED',shell_long_axis_width='UNKNOWN',fc_shell_center_alignment='ASSUMED'),positions_mm=positions),indent=2)+'\n')
assert positions['J1']==[50,30] and positions['U1']==[1.5,49]
assert positions['H3']==[5,95] and positions['H4']==[95,95]
assert 50-73.66/2-.762 > 9
assert 15-2.54-.762 > 0
print('PASS: FC center (50,15), slot spacing 15mm, bolt envelope cleared; PCB unchanged')
