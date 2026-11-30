"""Compare proposals without changing the adopted architecture or connection plan."""
import csv
import json
import re
from copy import deepcopy
from pathlib import Path
from check_fc_c_gpio import audit

ROOT=Path(__file__).resolve().parents[1]
RELOCATE={'ROMSEL_N':('D14','PJ1'), 'CPU_RW':('D15','PJ0'),
          'PPU_RD_N':('D16','PH1'), 'PPU_A13_N':('D38','PD7')}

def compare():
    base=audit()['assignments']
    sfc={r['mega_pin']:r for r in csv.DictReader((ROOT/'hardware/pinmap.csv').open()) if r['connection']=='gpio'}
    pads=set(re.findall(r'\(pad "([^"]+)"',(ROOT/'hardware/footprints/Dumper.pretty/MegaPro86_FHU.kicad_mod').read_text()))
    universe={'D'+str(i) for i in range(54)}|{'A'+str(i) for i in range(16)}
    reserved={'D0','D1','D3','D8'}
    results=[]
    for name,signals in [('baseline',[]),('separate_portb',list(RELOCATE)[:3]),('separate_address_control',list(RELOCATE))]:
        rows=deepcopy(base)
        for r in rows:
            if r['signal'] in signals:
                r['mega_pad'],r['avr_port']=RELOCATE[r['signal']]
            old=sfc.get(r['mega_pad'])
            r['sfc_signal']=old['signal'] if old else 'NC in SFC baseline'
            if old: assert old['avr_port']==r['avr_port']
        pins={r['mega_pad'] for r in rows}
        assert len(rows)==len(pins)==len({r['avr_port'] for r in rows})==54
        assert pins<=pads
        assert not pins & (reserved|{'D6','D9','D17'})
        address_ports={r['avr_port'][:2] for r in rows if re.fullmatch(r'(CPU|PPU)_A\d+',r['signal'])}
        controls={r['avr_port'][:2] for r in rows if r['signal'] in ('ROMSEL_N','CPU_RW','PPU_RD_N','PPU_WR_N','PPU_A13_N','M2')}
        used=pins|set(sfc)|reserved
        results.append(dict(variant=name,status='COMPARISON_ONLY',changed_signals=signals,
            fc_count=54,shared_count=len(pins&set(sfc)),new_gpio=len(pins-set(sfc)),
            total_occupied=len(used),free_gpio=sorted(universe-used),
            address_control_shared_ports=sorted(address_ports&controls),assignments=rows))
    assert [r['total_occupied'] for r in results]==[61,61,62]
    assert results[-1]['address_control_shared_ports']==[]
    return results

if __name__=='__main__':
    print(json.dumps(compare(),indent=2))
