"""Compare dual netlist to the validated SFC baseline and adopted FC60 plan."""
import csv
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict
from check_fc_connection_plan import plan
from validate_schematic import validate as validate_baseline
from create_footprints import ASSIGNMENTS

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'hardware/schematic/reports/netlist.xml'
TARGET=ROOT/'hardware/fc_sfc/reports/netlist.xml'

def validate(path=TARGET):
    errors=validate_baseline(BASE)
    def check(ok,msg):
        if not ok:errors.append(msg)
    base=ET.parse(BASE);tree=ET.parse(path)
    expected=defaultdict(set);nc=set()
    for net in base.findall('./nets/net'):
        nodes={(n.get('ref'),n.get('pin')) for n in net.findall('node')}
        if net.get('name').startswith('unconnected-'):nc.update(nodes)
        else:expected[net.get('name').removeprefix('/')].update(nodes)
    expected['EXP_REFRESH_MCU'].remove(('U1','D3'))
    expected['EXP_REFRESH_MCU'].add(('U1','D7'));nc.discard(('U1','D7'))
    fc=plan(); signals={}
    for r in fc:
        node=('J3',str(r['fc_pin']))
        if r['connection']=='nc':nc.add(node);continue
        net=r['signal'] if r['connection']=='power' else r['sfc_signal'] if r['sfc_signal']!='FC only' else 'FC_'+r['signal']
        signals[r['signal']]=net;expected[net].add(node)
        if r['connection']=='gpio':
            pad=('U1',r['mega_pad']);expected[net].add(pad);nc.discard(pad)
        if r['bias_ref']:
            expected[r['bias_rail']].add((r['bias_ref'],'1'))
            expected[net].add((r['bias_ref'],'2'))
    for ref in ['C4','C5','C6']:
        expected['+5V'].add((ref,'1'));expected['GND'].add((ref,'2'))
    for i,s in enumerate(['M2','ROMSEL_N','CPU_RW','IRQ_N','PPU_WR_N','PPU_RD_N',
                           'CIRAM_A10','CIRAM_CE_N','PPU_A0','PPU_D0'],18):
        expected[signals[s]].add(('TP'+str(i),'1'))
    actual={};actual_nc=set();seen=set()
    for net in tree.findall('./nets/net'):
        nodes={(n.get('ref'),n.get('pin')) for n in net.findall('node')}
        check(not seen&nodes,'Node appears on multiple nets');seen.update(nodes)
        if nodes&nc:
            check(len(nodes)==1 and nodes<=nc,'NC connected');actual_nc.update(nodes&nc)
        else:
            name=net.get('name').removeprefix('/')
            check(name not in actual,'Duplicate net '+name);actual[name]=nodes
    check(actual_nc==nc,'NC inventory differs')
    check(set(actual)==set(expected),'Net inventory differs')
    for net,nodes in expected.items():check(actual.get(net)==nodes,'Net membership: '+net)
    comps={c.get('ref'):c for c in tree.findall('./components/comp')}
    base_comps={c.get('ref') for c in base.findall('./components/comp')}
    extras={'J3'}|{f'R{i}' for i in range(8,14)}|{'C4','C5','C6'}|{f'TP{i}' for i in range(18,28)}
    check(set(comps)==base_comps|extras,'Component inventory: expected 51')
    fp=dict(ASSIGNMENTS)
    fp['J3']='FC60_Label_PosY'
    fp.update({f'R{i}':'R_MFS25_P7.62' for i in range(8,14)})
    fp.update(C3='C_Rubycon_50PX_D5_P2',C4='C_Murata_RDER71H104',C5='C_Murata_RDER71H104',C6='C_Rubycon_50PX_D5_P2')
    fp.update({f'TP{i}':'TP_Plated_D0.8' for i in range(18,28)})
    for ref,c in comps.items():
        check((c.findtext('footprint') or '')==('Dumper:'+fp[ref] if ref in fp else ''),'Footprint: '+ref)
        if ref in ('JP1','JP2'):check(c.findtext('value')=='OPEN - PADS ONLY','Jumper state: '+ref)
        if ref.startswith('R'):check(c.findtext('value')=='10k','Resistor: '+ref)
        if ref.startswith('C'):check(c.findtext('value')==('4.7uF' if ref in ('C3','C6') else '100nF'),'Capacitor: '+ref)
    with (ROOT/'hardware/fc_sfc/bom.csv').open() as f:
        bom=list(csv.DictReader(f))
    check({r['ref'] for r in bom if r['category'] in ('resistor','capacitor')}=={f'R{i}' for i in range(1,14)}|{f'C{i}' for i in range(1,7)},'BOM passives')
    for r in bom:
        if r['category'] in ('resistor','capacitor'):
            check(r['ref'] in comps and comps[r['ref']].findtext('value')==r['value'],'BOM value: '+r['ref'])
            for i in (1,2):check((r['ref'],str(i)) in actual.get(r['net_'+str(i)],set()),'BOM net: '+r['ref'])
    check(len([p for p in nc if p[0]=='U1'])==22,'U1 NC count')
    return errors

if __name__=='__main__':
    errors=validate(Path(sys.argv[1]) if len(sys.argv)>1 else TARGET)
    for error in errors:print('FAIL:',error)
    if not errors:print('PASS: 51 components, exact nets, 60 FC contacts, JP2=D7 open, 64 U1 connected/22 NC, BOM and footprints')
    sys.exit(bool(errors))
