"""Historical first C-architecture candidate; not the adopted GPIO assignment.

Use check_fc_connection_plan.py for the adopted mapping. This audit preserves
the original comparison baseline and does not change the SFC circuit or PCB.
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def candidate():
    rows = []
    def add(signal, pin, avr, direction):
        rows.append(dict(signal=signal, mega_pad=pin, avr_port=avr,
                         fc_direction=direction))
    for i in range(15):
        add('CPU_A'+str(i), 'A'+str(i),
            ('PF'+str(i)) if i < 8 else ('PK'+str(i-8)), 'output')
    ppu = [('D'+str(49-i), 'PL'+str(i)) for i in range(8)]
    ppu += [('D41','PG0'),('D40','PG1'),('D39','PG2'),
            ('D53','PB0'),('D52','PB1'),('D51','PB2')]
    for i,(pin,avr) in enumerate(ppu):
        add('PPU_A'+str(i),pin,avr,'output')
    for i in range(8):
        add('CPU_D'+str(i),'D'+str(37-i),'PC'+str(i),'input; future approved mapper writes only')
        add('PPU_D'+str(i),'D'+str(22+i),'PA'+str(i),'input; future writes not approved')
    for signal,pin,avr in [
        ('PPU_A13_N','A15','PK7'),('M2','D5','PE3'),
        ('ROMSEL_N','D10','PB4'),('CPU_RW','D11','PB5'),
        ('PPU_RD_N','D12','PB6'),('PPU_WR_N','D7','PH4')]:
        add(signal,pin,avr,'output')
    for signal,pin,avr in [('IRQ_N','D2','PE4'),
                           ('CIRAM_A10','D18','PD3'),
                           ('CIRAM_CE_N','D19','PD2')]:
        add(signal,pin,avr,'input')
    return rows


def audit():
    rows = candidate()
    fp = (ROOT/'hardware/footprints/Dumper.pretty/MegaPro86_FHU.kicad_mod').read_text()
    pads = set(re.findall(r'\(pad "([^"]+)"',fp))
    pins = {x['mega_pad'] for x in rows}
    assert len(rows) == len(pins) == len({x['avr_port'] for x in rows}) == 54
    assert pins <= pads, pins-pads
    with (ROOT/'hardware/pinmap.csv').open() as f:
        sfcpins = list(csv.DictReader(f))
    sfc = {x['mega_pin']:x for x in sfcpins if x['connection']=='gpio'}
    for r in rows:
        old = sfc.get(r['mega_pad'])
        r['sfc_signal'] = old['signal'] if old else 'NC in SFC baseline'
        if old:
            assert old['avr_port'] == r['avr_port'], r
    protected = {'D6','D9','D17','D8','D3','D0','D1'}
    assert not pins & protected
    all_gpio = {'D'+str(i) for i in range(54)} | {'A'+str(i) for i in range(16)}
    free = sorted(all_gpio-pins-protected)
    assert len(free)==9
    assert len(pins & set(sfc))==32
    return dict(status='HISTORICAL_SUPERSEDED_GPIO_CANDIDATE',
                superseded_by='docs/fc_gpio_timing_review.md', fc_gpio_count=54,
                new_gpio_vs_sfc=22, shared_sfc_gpio=32,
                retained_sfc_controls=['D6','D9','D17'],
                retained_expansion=['D8','D3'], uart0=['D0','D1'],
                occupied_including_uart=61, free_gpio=free, assignments=rows)


if __name__ == '__main__':
    print(json.dumps(audit(),ensure_ascii=False,indent=2))
