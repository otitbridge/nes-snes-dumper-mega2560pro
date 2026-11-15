"""Check a freshly exported KiCad XML netlist against stage-1 CSVs."""
import csv
from mega_pads import PADS, POWER
from create_footprints import ASSIGNMENTS
from collections import defaultdict
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]

def validate(path):
    errors=[]
    def check(ok,msg):
        if not ok: errors.append(msg)
    with (ROOT/'hardware/pinmap.csv').open() as f: pins=list(csv.DictReader(f))
    with (ROOT/'hardware/bom.csv').open() as f: bom=list(csv.DictReader(f))
    tree=ET.parse(path)
    expected=defaultdict(set)
    nc=set()
    for p in pins:
        node=('J1',p['slot_pin'])
        if p['connection']=='nc' and not p.get('reservation'): nc.add(node);continue
        expected[p['signal']].add(node)
        if p['connection']=='gpio': expected[p['signal']].add(('U1',p['mega_pin']))
    for pad,net in POWER.items():expected[net].add(('U1',pad))
    used={'D8','D3'} | {p['mega_pin'] for p in pins if p['connection']=='gpio'}
    nc.update(('U1',p) for p in PADS if p not in used and p not in POWER)
    for ref,pad,left,right in [('JP1','D8','EXP_WR_MCU','CART_WR_N'),('JP2','D3','EXP_REFRESH_MCU','REFRESH')]:
        expected[left].update({('U1',pad),(ref,'1')});expected[right].add((ref,'2'))
    for n,net in enumerate(['MASTER_CLK','CPU_CLK','CIC_CLK','CIC_DATA_1','CIC_RESET','CIC_DATA_0'],12):expected[net].add(('TP'+str(n),'1'))
    rc=[r for r in bom if r['category'] in ('resistor','capacitor')]
    for r in rc:
        for i in (1,2):expected[r[f'net_{i}']].add((r['ref'],str(i)))
    tps=['+5V','GND','CART_RD_N','CART_CS_N','CART_RESET_N','CART_WR_N','CART_A0','CART_A8','CART_A16','CART_D0','CART_D7']
    for i,net in enumerate(tps,1):expected[net].add((f'TP{i}','1'))
    actual={};seen=set();seen_nc=set()
    for net in tree.findall('./nets/net'):
        nodes={(n.get('ref'),n.get('pin')) for n in net.findall('node')}
        check(not seen.intersection(nodes),'Node on more than one net');seen.update(nodes)
        if nodes & nc:
            check(len(nodes)==1 and nodes<=nc,'NC connected to another pin')
            seen_nc.update(nodes & nc);continue
        name=net.get('name').removeprefix('/')
        check(name not in actual, f'Duplicate net {name}')
        actual[name]=nodes
    check(seen_nc==nc,'Missing NC nodes')
    check(set(actual)==set(expected),'Unexpected or missing nets')
    for name,nodes in expected.items():check(actual.get(name)==nodes,f'{name}: expected {sorted(nodes)}, got {sorted(actual.get(name,set()))}')
    comps={c.get('ref'):c for c in tree.findall('./components/comp')}
    check(set(comps)=={'U1','J1','JP1','JP2'}|{r['ref'] for r in rc}|{f'TP{i}' for i in range(1,18)},'Component inventory')
    for ref in ('JP1','JP2'):check(comps.get(ref) is not None and comps[ref].findtext('value')=='OPEN - PADS ONLY',ref+': open assembly state')
    for r in rc:check(comps.get(r['ref']) is not None and comps[r['ref']].findtext('value')==r['value'],f'{r["ref"]}: value')
    for ref,c in comps.items():check((c.findtext('footprint') or '') == ('Dumper:'+ASSIGNMENTS[ref] if ref in ASSIGNMENTS else ''),f'{ref}: unapproved footprint')
    return errors

if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'hardware/schematic/reports/netlist.xml'
    issues=validate(path)
    for issue in issues: print('FAIL:',issue)
    if not issues:print('PASS: exact net membership, NC isolation, 31 components, values, reviewed footprint assignments')
    sys.exit(bool(issues))
