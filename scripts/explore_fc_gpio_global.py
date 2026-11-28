"""Historical grouped-port comparison; not the adopted control assignment."""
import csv
import itertools
import json
import re
from pathlib import Path
from copy import deepcopy
from check_fc_c_gpio import audit

ROOT=Path(__file__).resolve().parents[1]
PINS={
    'PA':['D'+str(i) for i in range(22,30)],
    'PB':['D53','D52','D51','D50','D10','D11','D12','D13'],
    'PC':['D'+str(i) for i in range(37,29,-1)],
    'PF':['A'+str(i) for i in range(8)],
    'PK':['A'+str(i) for i in range(8,16)],
    'PL':['D'+str(i) for i in range(49,41,-1)]}
ROLES=['cpu_low','cpu_high','ppu_low','ppu_high','cpu_data','ppu_data']

def explore():
    current=audit()['assignments']
    with (ROOT/'hardware/pinmap.csv').open() as f:
        sfc={r['signal']:r for r in csv.DictReader(f) if r['connection']=='gpio'}
    candidates=[]
    for perm in itertools.permutations(PINS):
        ports=dict(zip(ROLES,perm))
        # PB7 may be loaded by the board LED; neither bus uses it.
        if ports['ppu_high']!='PB':continue
        proposed_sfc={}
        for i in range(24):
            port=ports[['cpu_low','cpu_high','ppu_low'][i//8]]
            proposed_sfc['CART_A'+str(i)]=PINS[port][i%8]
        for i in range(8):proposed_sfc['CART_D'+str(i)]=PINS[ports['cpu_data']][i]
        changes=sum(v!=sfc[k]['mega_pin'] for k,v in proposed_sfc.items())
        data_changes=sum(PINS[ports[role]][i]!=next(r['mega_pad'] for r in current if r['signal']==bus+'_D'+str(i))
                         for role,bus in [('cpu_data','CPU'),('ppu_data','PPU')] for i in range(8))
        candidates.append(dict(ports=ports,sfc_bus_pin_changes=changes,fc_data_pin_changes=data_changes))
    candidates.sort(key=lambda c:(c['sfc_bus_pin_changes'],c['fc_data_pin_changes']))
    best=candidates[0]; ports=best['ports']
    assert len(candidates)==120 and best['sfc_bus_pin_changes']==0 and best['fc_data_pin_changes']==0
    rows=deepcopy(current)
    control={'ROMSEL_N':('D41','PG0'),'CPU_RW':('D40','PG1'),
             'PPU_RD_N':('D39','PG2'),'PPU_WR_N':('D4','PG5')}
    for r in rows:
        s=r['signal'];m=re.fullmatch(r'(CPU|PPU)_([AD])(\d+)',s)
        if m:
            bus,kind,i=m.group(1).lower(),m.group(2),int(m.group(3))
            role=bus+'_data' if kind=='D' else bus+('_low' if i<8 else '_high')
            port=ports[role];bit=i if kind=='D' else i%8
            r['mega_pad'],r['avr_port']=PINS[port][bit],port+str(bit)
        elif s=='PPU_A13_N':r['mega_pad'],r['avr_port']='D12','PB6'
        elif s in control:r['mega_pad'],r['avr_port']=control[s]
        old=next((v for v in sfc.values() if v['mega_pin']==r['mega_pad']),None)
        r['sfc_signal']=old['signal'] if old else 'NC in SFC baseline'
    pins={r['mega_pad'] for r in rows}
    assert len(rows)==len(pins)==len({r['avr_port'] for r in rows})==54
    padnames=set(re.findall(r'\(pad "([^"]+)"',(ROOT/'hardware/footprints/Dumper.pretty/MegaPro86_FHU.kicad_mod').read_text()))
    assert pins<=padnames
    sfcpins={v['mega_pin'] for v in sfc.values()}
    assert len(pins&sfcpins)==31
    assert not pins&{'D0','D1','D3','D8','D6','D9','D17','D13','D14','D15','D20','D21'}
    used=pins|sfcpins|{'D0','D1','D3','D8'}
    free=sorted(({'D'+str(i) for i in range(54)}|{'A'+str(i) for i in range(16)})-used)
    assert len(used)==62 and len(free)==8
    # Verify full address+complement construction over all 14-bit PPU addresses.
    for addr in range(16384):
        low=addr&255;high=((addr>>8)&63)|((1-((addr>>13)&1))<<6)
        assert low|((high&63)<<8)==addr
        assert ((high>>5)&1)!=((high>>6)&1)
    return dict(status='HISTORICAL_SUPERSEDED_GLOBAL_REVIEW',
                superseded_by='docs/fc_gpio_timing_review.md',
                search_scope='120 six-port permutations, PPU high+complement on PB0..6; PB7 excluded',
                scored_candidates=candidates,selected=best,assignments=rows,
                fc_gpio=54,sfc_shared=31,new_gpio=23,total_occupied=62,free_gpio=free,
                exhaustive_ppu_address_cases=16384)

if __name__=='__main__':print(json.dumps(explore(),indent=2))
