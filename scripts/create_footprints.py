"""Generate reviewed two-pad footprints; dimensions in mm."""
from pathlib import Path
import re
from mega_pads import PADS
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hardware/footprints/Dumper.pretty'
ASSIGNMENTS = {'U1': 'MegaPro86_FHU', 'C1': 'C_Murata_RDER71H104', 'C2': 'C_Murata_RDER71H104',
               'C3': 'C_Murata_RDEC71H475', 'JP1': 'OpenPads_P2.54', 'JP2': 'OpenPads_P2.54'}
def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    generate_mega()
    for name, pitch, length, width, drill, pad in [
        ('C_Murata_RDER71H104', 2.5, 5.0, 2.5, 0.8, 1.8),
        ('C_Murata_RDEC71H475', 5.0, 5.5, 3.15, 0.8, 1.8),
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

if __name__ == '__main__': generate()
