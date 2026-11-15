"""Generate the logical-only draft from the reviewed CSVs; no footprints."""
import csv
import json
from pathlib import Path
import uuid
from mega_pads import PADS, POWER
from create_footprints import ASSIGNMENTS
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'hardware/schematic'
NAME='sfc_dumper'
def uid(s): return str(uuid.uuid5(uuid.NAMESPACE_URL, 'sfc-dumper/draft/'+s))
def q(s): return json.dumps(str(s),ensure_ascii=False)
def effects(size=1.27, extra=''):return f'(effects (font (size {size} {size})) {extra})'
def prop(k,v,x,y,hide=False):return f'(property {q(k)} {q(v)} (at {x} {y} 0) {effects(extra="hide" if hide else "")})'
def pin(num,name,x,y,angle,kind):return f'(pin {kind} line (at {x} {y} {angle}) (length 5.08) (name {q(name)} {effects(1)}) (number {q(num)} {effects(.9)}))'
def boxlib(name,pins,width,height):
 return f'''(symbol "Draft:{name}" (pin_names (offset 1)) (in_bom yes) (on_board yes)
 {prop('Reference','U',0,5)} {prop('Value',name,0,2)}
 (symbol "{name}_0_1" (rectangle (start {-width/2} 2.54) (end {width/2} {-height}) (stroke (width .254) (type default)) (fill (type background))))
 (symbol "{name}_1_1" {''.join(pins)}))'''
with (ROOT/'hardware/pinmap.csv').open() as f: rows=list(csv.DictReader(f))
with (ROOT/'hardware/bom.csv').open() as f: bom=list(csv.DictReader(f))
gpio=[r for r in rows if r['connection']=='gpio']
used={r['mega_pin']:r for r in gpio}
reserved={'D8':'EXP_WR_MCU','D3':'EXP_REFRESH_MCU'}
module=[(n,n,used[n]['signal'] if n in used else reserved.get(n,POWER.get(n)),
         used[n]['mcu_direction'] if n in used else 'passive' if n in reserved else 'power_out' if n in ('5V1','GND1') else 'passive') for n in PADS]
mpins=[]
for i,(n,name,net,kind) in enumerate(module):
 side=i//43; row=i%43
 mpins.append(pin(n,name,-55.88 if side==0 else 55.88,-row*3.81,0 if side==0 else 180,kind))
libs=[boxlib('MegaPro86',mpins,101.6,42*3.81+3)]
libs.append(boxlib('OpenHeader2',[pin('1','MCU',-10.16,0,0,'passive'),pin('2','CART',10.16,0,180,'passive')],10.16,2.54))
jpins=[]
for i,r in enumerate(rows):
 kind='output' if r['mcu_direction']=='input' else 'input' if r['connection'] in ('gpio','fixed') else 'power_in' if r['connection']=='power' else 'passive'
 jpins.append(pin(r['slot_pin'],r['signal'],-30.08,-i*3.81,0,kind))
libs.append(boxlib('SFC62Logical',jpins,50,61*3.81+3))
for name,shape in [('R','(rectangle (start -1.27 2.54) (end 1.27 -2.54) (stroke (width .254) (type default)) (fill (type none)))'),('C','(polyline (pts (xy -2.54 .76) (xy 2.54 .76)) (stroke (width .254) (type default)) (fill (type none))) (polyline (pts (xy -2.54 -.76) (xy 2.54 -.76)) (stroke (width .254) (type default)) (fill (type none)))')]:
 length=2.54 if name=='R' else 4.32
 pins=''.join(pin(str(i),'',0,y,a,'passive').replace('(length 5.08)',f'(length {length})') for i,y,a in [(1,5.08,270),(2,-5.08,90)])
 libs.append(f'(symbol "Draft:{name}" (pin_names hide) (in_bom yes) (on_board yes) {prop("Reference",name,4,2)} {prop("Value",name,4,-2)} (symbol "{name}_0_1" {shape}) (symbol "{name}_1_1" {pins}))')
libs.append(f'(symbol "Draft:TP" (pin_names hide) (in_bom no) (on_board yes) {prop("Reference","TP",0,4)} {prop("Value","TestPoint",0,2)} (symbol "TP_0_1" (circle (center 0 0) (radius 1) (stroke (width .254) (type default)) (fill (type none)))) (symbol "TP_1_1" {pin("1","",0,-5.08,90,"passive").replace("(length 5.08)","(length 4.08)")}))')
items=[]
def text(s,x,y,size=1.5):items.append(f'(text {q(s)} (at {x} {y} 0) {effects(size,"(justify left)")} (uuid {uid("text"+s)}))')
def symbol(lib,ref,value,x,y):
 ident=uid(ref)
 items.append(f'''(symbol (lib_id "Draft:{lib}") (at {x} {y} 0) (unit 1) (in_bom {'no' if lib in ('TP','OpenHeader2') else 'yes'}) (on_board yes) (dnp no) (uuid {ident})
 {prop('Reference',ref,x+7 if lib in ('R','C') else x,y-3 if lib in ('R','C') else y-10)}
 {prop('Value',value,x+12 if lib in ('R','C') else x,y+1 if lib in ('R','C') else y-6)}
 {prop('Footprint','Dumper:'+ASSIGNMENTS[ref] if ref in ASSIGNMENTS else '',x,y,True)}
 {prop('Status','LOGICAL ONLY; PHYSICAL PINS AND FOOTPRINT UNVERIFIED',x,y,True)}
 (instances (project "{NAME}" (path "/{uid('root')}" (reference {q(ref)}) (unit 1)))))''')
def wire(x,y,xx,yy):items.append(f'(wire (pts (xy {x} {y}) (xy {xx} {yy})) (stroke (width 0) (type default)) (uuid {uid(f"wire{x},{y},{xx},{yy}")}))')
def label(net,x,y):items.append(f'(label {q(net)} (at {x} {y} 0) {effects(1,"(justify left bottom)")} (uuid {uid(f"label{net}{x},{y}")}))')
symbol('MegaPro86','U1','Mega2560 Pro TYPE-C (86-pad basis)',125.73,45.72)
for i,(_,_,net,_) in enumerate(module):
 side=i//43; y=round(45.72+(i%43)*3.81,4); x=69.85 if side==0 else 181.61
 if net:
  end=30.48 if side==0 else 191.77
  wire(x,y,end,y);label(net,end,y)
 else: items.append(f'(no_connect (at {x} {y}) (uuid {uid("u1nc"+module[i][0])}))')
symbol('SFC62Logical','J1','SFC 62 contacts (OSCR numbering)',330,50)
for i,r in enumerate(rows):
 y=round(50+i*3.81,4)
 if r['connection']=='nc' and not r.get('reservation'): items.append(f'(no_connect (at 299.92 {y}) (uuid {uid("nc"+r["slot_pin"])}))')
 else:wire(299.92,y,260,y);label(r['signal'],260,y)
for i,r in enumerate(bom[:10]):
 x=455;y=55+i*29
 symbol(r['ref'][0],r['ref'],r['value'],x,y)
 wire(x,y-5.08,x,y-10);label(r['net_1'],x,y-10)
 wire(x,y+5.08,x,y+10);label(r['net_2'],x,y+10)
 text('THT; '+('1%; >=0.125W' if i<7 else r['dielectric']+'; >=16V')+'; '+r['placement'],477,y+6,1.1)
tps=['+5V','GND','CART_RD_N','CART_CS_N','CART_RESET_N','CART_WR_N','CART_A0','CART_A8','CART_A16','CART_D0','CART_D7']
for i,net in enumerate(tps):
 x=50+(i%3)*62;y=255+(i//3)*30
 symbol('TP','TP'+str(i+1),net,x,y);wire(x,y+5.08,x,y+10);label(net,x,y+10)
text('SFC ROM DUMPER - LOGICAL SCHEMATIC DRAFT',25,20,3)
for i,net in enumerate(['MASTER_CLK','CPU_CLK','CIC_CLK','CIC_DATA_1','CIC_RESET','CIC_DATA_0']):
 x=210.82+(i%3)*31.75;y=309.88+(i//3)*25.4
 symbol('TP','TP'+str(i+12),net,x,y);wire(x,y+5.08,x,y+10.16);label(net,x,y+10.16)
for i,(ref,left,right) in enumerate([('JP1','EXP_WR_MCU','CART_WR_N'),('JP2','EXP_REFRESH_MCU','REFRESH')]):
 x=398.78;y=309.88+i*25.4
 symbol('OpenHeader2',ref,'OPEN - PADS ONLY',x,y)
 wire(x-10.16,y,x-30.48,y);label(left,x-30.48,y)
 wire(x+10.16,y,x+15.24,y);label(right,x+15.24,y)
text('NOT FOR PCB TRANSFER / MANUFACTURE - footprints and module physical pads unverified',25,29,2)
text('U1: 86 reference pads; ICSP pads isolated, ICSP socket DNP.',25,218)
text('D0/D1: USART0 reserved. D8: JP1 open; D16: no cartridge connection. Serial2 prohibited.',25,226)
text('J2 sockets: part selection pending; TYPE-C module fit unverified.',25,234)
text('Data bus INPUT ONLY. JP1/JP2 MUST remain open in initial version.',25,242)
text('Disconnect all power before cartridge exchange.',250,377)
text('R1-R7 / C1-C3: Akizuki THT parts, exact part numbers and lead spacing TBD.',25,377)
text('C1 near J1-27; C2 near J1-58; C3 near slot. USB 5V path requires physical verification.',25,385)
text('Logical connectivity reviewed; physical verification and footprints still pending.',25,393)
s=f'''(kicad_sch (version 20250114) (generator "eeschema") (uuid {uid('root')}) (paper "A2")
(title_block (title "SFC ROM dumper - logical draft") (date "2026-11-15") (rev "0.1-draft") (comment 1 "NOT FOR MANUFACTURE"))
(lib_symbols {''.join(libs)})
{chr(10).join(items)}
)'''
# Use the default 50 mil connection grid, including embedded library pins.
import re
def snap_coords(text):
 return re.sub(r'\((at|xy) (-?[0-9.]+) (-?[0-9.]+)', lambda m: '('+m[1]+' '+str(round(round(float(m[2])/1.27)*1.27,4))+' '+str(round(round(float(m[3])/1.27)*1.27,4)),text)
OUT.mkdir(exist_ok=True)
(OUT/(NAME+'.kicad_sch')).write_text(snap_coords(s))
(OUT/'Draft.kicad_sym').write_text('(kicad_symbol_lib (version 20250114) (generator "kicad_symbol_editor") '+snap_coords(''.join(libs).replace('"Draft:', '"'))+')')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Draft") (type "KiCad") (uri "${KIPRJMOD}/Draft.kicad_sym") (options "") (descr "Project logical symbols; no physical footprint mapping")))')
