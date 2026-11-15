"""Check approved C65 top-view numbering independently of source conversion."""
import csv
import re
from pathlib import Path
from create_footprints import ASSIGNMENTS

ROOT = Path(__file__).resolve().parents[1]
name = ASSIGNMENTS['J1']
content = (ROOT / f'hardware/footprints/Dumper.pretty/{name}.kicad_mod').read_text()
pads = re.findall(r'\(pad "(\d+)" thru_hole circle \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\) \(drill ([\d.]+)\)', content)
assert len(pads) == 62
positions = {int(n): (float(x), float(y)) for n,x,y,_,_,_ in pads}
assert set(positions) == set(range(1,63))
offsets = [0,2.5,5,7.5] + [15+2.5*i for i in range(23)] + [77.5,80,82.5,85]
for i, offset in enumerate(offsets):
    assert positions[i+1] == (offset-42.5, 2.5)
    assert positions[i+32] == (offset-42.5, -2.5)
assert all((float(w),float(h),float(d)) == (1.524,1.524,0.762) for _,_,_,w,h,d in pads)
with (ROOT/'hardware/pinmap.csv').open() as f:
    rows = list(csv.DictReader(f))
assert {int(r['slot_pin']) for r in rows} == set(positions)
with (ROOT/'hardware/schematic/reports/slot_pad_mapping.csv').open('w') as f:
    writer = csv.writer(f)
    writer.writerow(['slot_pin','local_x_mm','local_y_mm','C65_x_mm','C65_y_mm'] + list(rows[0].keys())[1:])
    for row in rows:
        n = int(row['slot_pin'])
        x,y = positions[n]
        writer.writerow([n,x,y,x+50,y+5] + list(row.values())[1:])
print('PASS: 62 slot pads, C65 orientation, pitch, drill and pinmap coverage')
