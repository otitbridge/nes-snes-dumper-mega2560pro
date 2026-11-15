"""Generate reviewed two-pad footprints; dimensions in mm."""
from pathlib import Path
import re
from mega_pads import PADS
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hardware/footprints/Dumper.pretty'
ASSIGNMENTS = {'J1': 'SFC62_Label_PosY', 'U1': 'MegaPro86_FHU', 'C1': 'C_Murata_RDER71H104', 'C2': 'C_Murata_RDER71H104',
               'C3': 'C_Murata_RDEC71H475', 'JP1': 'OpenPads_P2.54', 'JP2': 'OpenPads_P2.54'}
ASSIGNMENTS.update({f'R{i}': 'R_MFS25_P7.62' for i in range(1,8)})
ASSIGNMENTS.update({f'TP{i}': 'TP_Plated_D0.8' for i in range(1,18)})

def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    generate_mega()
    generate_slot_and_tp()
    for name, pitch, length, width, drill, pad in [
        ('C_Murata_RDER71H104', 2.5, 5.0, 2.5, 0.8, 1.8),
        ('C_Murata_RDEC71H475', 5.0, 5.5, 3.15, 0.8, 1.8),
        ('R_MFS25_P7.62', 7.62, 4.0, 2.1, 0.8, 1.8),
        ('OpenPads_P2.54', 2.54, 5.08, 2.54, 1.0, 1.8)]:
        x1, x2 = (pitch-length)/2, (pitch+length)/2
        lines = [f'(footprint "{name}" (version 20241229) (generator "pcbnew") (layer "F.Cu")',
                 '(attr through_hole'+(' exclude_from_bom' if name.startswith('Open') else '')+')',
                 '(fp_text reference "REF**" (at 0 -3) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
                 f'(fp_text value "{name}" (at 0 3) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
                 f'(fp_rect (start {x1} {-width/2}) (end {x2} {width/2}) (stroke (width 0.1) (type default)) (fill none) (layer "F.Fab"))',
                 f'(fp_rect (start {min(x1,-pad/2)-0.5} {-max(width,pad)/2-0.5}) (end {max(x2,pitch+pad/2)+0.5} {max(width,pad)/2+0.5}) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))']
        for n,x in [(1,0),(2,pitch)]:
            lines.append(f'(pad "{n}" thru_hole circle (at {x} 0) (size {pad} {pad}) (drill {drill}) (layers "*.Cu" "*.Mask"))')
        (OUT / (name+'.kicad_mod')).write_text('\n'.join(lines)+')\n')
    (ROOT/'hardware/schematic/fp-lib-table').write_text('(fp_lib_table (version 7) (lib (name "Dumper") (type "KiCad") (uri "${KIPRJMOD}/../footprints/Dumper.pretty") (options "") (descr "Project footprints")))\n')
def generate_mega():
    source = ROOT/'hardware/reference/AlarmSiren_Clone_Mega2560_Pro_Socket.kicad_mod'
    pads = re.findall(r'\(pad "([^"\n]+)" thru_hole (?:oval|rect) \(at ([\d.]+) ([\d.]+)\)', source.read_text())
    assert len(pads)==86 and {p[0] for p in pads}==set(PADS)
    lines = ['(footprint "MegaPro86_FHU" (version 20241229) (generator "pcbnew") (layer "F.Cu")',
             '(attr through_hole)',
             '(descr "Alarm-Siren 86-pad basis; FHU sockets; TYPE-C fit unverified; CC-BY-SA-4.0")',
             '(fp_text reference "REF**" (at 27 -3) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
             '(fp_text value "MegaPro86_FHU" (at 27 41) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))']
    # Provisional 53 x 37 module envelope, centred on shared header extents.
    rects = [(0.805,0.55,53.805,37.55,'F.Fab'),
             (0.385,32.96,54.225,38.16,'F.Fab'),
             (13.085,-0.06,54.225,5.14,'F.Fab'),
             (48.835,4.83,54.035,12.95,'F.Fab'),
             (-0.5,-1.0,55.0,39.0,'F.CrtYd')]
    for x1,y1,x2,y2,layer in rects:
        lines.append(f'(fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.05) (type default)) (fill none) (layer "{layer}"))')
    icsp = {'MISO','MOSI','SCK','5V2','GND4','RST2'}
    for name,x,y in pads:
        drill = 1.016 if name in icsp else 1.02
        lines.append(f'(pad "{name}" thru_hole circle (at {x} {y}) (size 1.8 1.8) (drill {drill}) (layers "*.Cu" "*.Mask"))')
    (OUT/'MegaPro86_FHU.kicad_mod').write_text('\n'.join(lines)+')\n')

def generate_slot_and_tp():
    tp = '(footprint "TP_Plated_D0.8" (version 20241229) (generator "pcbnew") (layer "F.Cu") (attr through_hole exclude_from_bom) (fp_text reference "REF**" (at 0 -2) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15)))) (fp_circle (center 0 0) (end 1.5 0) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd")) (pad "1" thru_hole circle (at 0 0) (size 1.8 1.8) (drill 0.8) (layers "*.Cu" "*.Mask")))'
    (OUT/'TP_Plated_D0.8.kicad_mod').write_text(tp+'\n')
    source=(ROOT/'hardware/reference/oscr_snes_adapter.kicad_pcb').read_text()
    block=source.split('(footprint "!sanni:SNES Slot"',1)[1].split('\n  (footprint',1)[0]
    pads=re.findall(r'\(pad "(\d+)" thru_hole circle \(at ([\d.]+) ([\d.]+) 90\)',block)
    assert len(pads)==62 and {int(n) for n,_,_ in pads}==set(range(1,63))
    lines=['(footprint "SFC62_Label_PosY" (version 20241229) (generator "pcbnew") (layer "F.Cu") (attr through_hole)',
           '(descr "Label face +Y; top view 1-31 lower row; OSCR derived CC-BY-4.0")',
           '(fp_text reference "REF**" (at 0 -7) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))',
           '(fp_text value "LABEL SIDE +Y" (at 0 7) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))',
           '(fp_rect (start -48 -4.5) (end 48 4.5) (stroke (width 0.1) (type default)) (fill none) (layer "F.Fab"))',
           '(fp_rect (start -48.5 -5) (end 48.5 5) (stroke (width 0.05) (type default)) (fill none) (layer "F.CrtYd"))']
    for n,x,y in pads:
        # Pure rotation + translation, no reflection of original top-side data.
        lines.append(f'(pad "{n}" thru_hole circle (at {float(y)-42.5} {2.5-float(x)}) (size 1.524 1.524) (drill 0.762) (layers "*.Cu" "*.Mask"))')
    for label,x,y in [('32',-42.5,-5.8),('62',42.5,-5.8),('1',-42.5,5.8),('31',42.5,5.8),('LABEL SIDE',0,5.8)]:
        lines.append(f'(fp_text user "{label}" (at {x} {y}) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
    (OUT/'SFC62_Label_PosY.kicad_mod').write_text('\n'.join(lines)+')\n')

if __name__ == '__main__': generate()
