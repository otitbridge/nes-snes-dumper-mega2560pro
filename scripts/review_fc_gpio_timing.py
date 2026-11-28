"""Audit the adopted GPIO assignment and historical control alternatives.

Never modify circuit/PCB files. Historical alternatives use the SFC C85 baseline.

Normal use is offline. --import-reference accepts downloaded upstream headers
and records factual pin/register tables plus their source hashes.
"""
import argparse
import csv
import hashlib
import itertools
import json
import re
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path

from explore_fc_gpio_global import explore

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / 'docs/studies/mega_gpio_reference.json'
REPORT = ROOT / 'docs/studies/fc_gpio_timing_review.json'
ADOPTED_CANDIDATE = 'cpu_trio_sfc_ph'
ADOPTED_ON = '2026-11-28'
CPU = ['M2', 'ROMSEL_N', 'CPU_RW']
PPU = ['PPU_RD_N', 'PPU_WR_N']
INPUTS = ['IRQ_N', 'CIRAM_A10', 'CIRAM_CE_N']


def import_reference(mega_path, avr_path):
    mega = Path(mega_path).read_text()
    avr = Path(avr_path).read_text()
    uncommented = re.sub(r'/\*.*?\*/|//[^\n]*', '', mega, flags=re.S)

    def array(name):
        body = re.search(r'\b' + name + r'\[\]\s*=\s*\{(.*?)\}',
                         uncommented, re.S).group(1)
        return [v.strip() for v in body.split(',') if v.strip()]

    ports = array('digital_pin_to_port_PGM')
    bits = [int(re.fullmatch(r'_BV\(\s*(\d)\s*\)', v).group(1))
            for v in array('digital_pin_to_bit_mask_PGM')]
    timers = array('digital_pin_to_timer_PGM')
    assert len(ports) == len(bits) == len(timers) == 70
    pins = {('D' + str(i) if i < 54 else 'A' + str(i - 54)):
            dict(arduino_number=i, avr_port=ports[i] + str(bits[i]),
                 timer=timers[i]) for i in range(70)}
    registers = {}
    for name, space, address in re.findall(
            r'#\s*define\s+((?:PORT|PIN|DDR)[A-L])\s+'
            r'_SFR_(IO|MEM)8\((0[xX][0-9a-fA-F]+)\)', avr):
        addr = int(address, 16)
        registers[name] = dict(data_address=addr + 32 if space == 'IO' else addr,
                               in_out_access=space == 'IO' and addr <= 63)
    assert len(registers) == 33
    result = dict(
        status='REFERENCE_FACTS_NOT_TYPE_C_HARDWARE_VERIFICATION',
        checked_date='2026-11-28',
        sources=[
            dict(url='https://raw.githubusercontent.com/arduino/ArduinoCore-avr/master/variants/mega/pins_arduino.h',
                 sha256=hashlib.sha256(Path(mega_path).read_bytes()).hexdigest()),
            dict(url='https://raw.githubusercontent.com/avrdudes/avr-libc/main/include/avr/iomxx0_1.h',
                 sha256=hashlib.sha256(Path(avr_path).read_bytes()).hexdigest())],
        pins=pins, registers=registers)
    REFERENCE.write_text(json.dumps(result, indent=2) + '\n')


def variants(reference):
    baseline = explore()['assignments']
    with (ROOT / 'hardware/pinmap.csv').open() as f:
        sfc = {r['signal']: r['mega_pin'] for r in csv.DictReader(f)
               if r['connection'] == 'gpio'}
    netlist = ET.parse(ROOT / 'hardware/schematic/reports/netlist.xml')
    reservations = {}
    for ref in ['JP1', 'JP2']:
        nets = [n for n in netlist.findall('./nets/net')
                if any(p.get('ref') == ref and p.get('pin') == '1'
                       for p in n.findall('node'))]
        assert len(nets) == 1
        reservations[ref] = next(p.get('pin') for p in nets[0].findall('node')
                                 if p.get('ref') == 'U1')
    assert reservations == {'JP1': 'D8', 'JP2': 'D3'}

    def make(name, moves=None, sfc_moves=None, jp_moves=None):
        rows = deepcopy(baseline)
        for row in rows:
            pin = (moves or {}).get(row['signal'], row['mega_pad'])
            assert reference['pins'][pin]['avr_port'] == row['avr_port'] or row['signal'] in (moves or {})
            row['mega_pad'] = pin
            row['avr_port'] = reference['pins'][pin]['avr_port']
            row.pop('sfc_signal', None)
        return dict(name=name, assignments=rows,
                    sfc={**sfc, **(sfc_moves or {})},
                    reservations={**reservations, **(jp_moves or {})})

    pair = dict(M2='D5', ROMSEL_N='D2', CPU_RW='D39',
                PPU_RD_N='D41', PPU_WR_N='D40', IRQ_N='D18',
                CIRAM_A10='D19', CIRAM_CE_N='D38')
    return [
        make('previous_global'),
        make('cpu_edge_pair', pair),
        make('cpu_trio_jp2_pg', {**pair, 'CPU_RW': 'D3'}, jp_moves={'JP2': 'D39'}),
        make('cpu_trio_sfc_ph', {**pair, 'CPU_RW': 'D3'}, jp_moves={'JP2': 'D7'}),
        make('all_five_ph', dict(M2='D6', ROMSEL_N='D7', CPU_RW='D8',
                                PPU_RD_N='D9', PPU_WR_N='D17'),
             sfc_moves=dict(CART_CS_N='D41', CART_RD_N='D40', CART_RESET_N='D39'),
             jp_moves={'JP1': 'D4'}),
        make('timer0_m2', dict(M2='D4', ROMSEL_N='D41', CPU_RW='D40',
                              PPU_RD_N='D39', PPU_WR_N='D7'))
    ], sfc, reservations


def review():
    ref = json.loads(REFERENCE.read_text())
    candidates, old_sfc, old_jp = variants(ref)
    all_pins = set(ref['pins'])
    pads = set(re.findall(r'\(pad "([^"]+)"',
                         (ROOT / 'hardware/footprints/Dumper.pretty/MegaPro86_FHU.kicad_mod').read_text()))
    assert all_pins <= pads
    official = ref['pins']
    with (ROOT / 'hardware/pinmap.csv').open() as f:
        baseline_rows = list(csv.DictReader(f))
    for row in baseline_rows:
        if row['connection'] == 'gpio':
            assert official[row['mega_pin']]['avr_port'] == row['avr_port']

    def port(pin):
        return official[pin]['avr_port'][:2]

    def io_cycles(pin):
        # AVRe direct register I/O only; not a compiled bus-operation benchmark.
        return 1 if ref['registers']['PORT' + port(pin)[1]]['in_out_access'] else 2

    for candidate in candidates:
        candidate['status'] = ('ADOPTED_SCHEMATIC_DONE_PCB_PENDING' if candidate['name'] == ADOPTED_CANDIDATE
                               else 'NOT_ADOPTED_COMPARISON')
        rows = candidate['assignments']
        fc = {r['signal']: r['mega_pad'] for r in rows}
        pins = set(fc.values())
        sfc = candidate['sfc']
        jp = candidate['reservations']
        assert len(rows) == len(fc) == len(pins) == 54
        assert len({official[p]['avr_port'] for p in pins}) == 54
        assert len(set(sfc.values())) == 35
        assert len(set(jp.values())) == 2
        assert not pins & {'D0', 'D1', 'D13', 'D14', 'D15', 'D20', 'D21'}
        assert not pins & {sfc[s] for s in ['CART_CS_N', 'CART_RD_N', 'CART_RESET_N']}
        assert not set(jp.values()) & (pins | set(sfc.values()) | {'D0', 'D1'})
        # Check intended inter-console sharing by signal, not just pin counts.
        for i in range(15):
            assert fc['CPU_A' + str(i)] == sfc['CART_A' + str(i)]
        for i in range(8):
            assert fc['PPU_A' + str(i)] == sfc['CART_A' + str(i + 16)]
            assert fc['CPU_D' + str(i)] == sfc['CART_D' + str(i)]
        assert sfc['CART_A15'] not in pins
        occupied = pins | set(sfc.values()) | set(jp.values()) | {'D0', 'D1'}
        assert len(pins & set(sfc.values())) == 31
        assert len(occupied) == 62
        assert official[fc['M2']]['timer'] in {'TIMER3A', 'TIMER4A', 'TIMER0B'}
        assert official[fc['IRQ_N']]['avr_port'] in {'PE4', 'PD3'}  # INT4 / INT3
        changed = {s: dict(before=old_sfc[s], after=p)
                   for s, p in sfc.items() if p != old_sfc[s]}
        changed.update({s: dict(before=old_jp[s], after=p)
                        for s, p in jp.items() if p != old_jp[s]})
        groups = {name: sorted({port(fc[s]) for s in signals})
                  for name, signals in [('cpu_controls', CPU), ('ppu_controls', PPU),
                                        ('inputs', INPUTS), ('m2_romsel', CPU[:2])]}
        groups['sfc_controls_and_reservations'] = sorted({port(p) for p in
            [sfc['CART_CS_N'], sfc['CART_RD_N'], sfc['CART_RESET_N'], *jp.values()]})
        candidate['metrics'] = dict(
            fc_gpio=54, sfc_shared_core_gpio=31, fc_gpio_not_in_sfc_core=23,
            occupied_gpio=62, free_gpio=sorted(all_pins - occupied, key=lambda p: official[p]['arduino_number']),
            groups=groups, m2_timer=official[fc['M2']]['timer'],
            simultaneous_m2_romsel_latch_write=len(groups['m2_romsel']) == 1,
            m2_romsel_single_store_cycles=io_cycles(fc['M2']) if len(groups['m2_romsel']) == 1 else None,
            sfc_connection_changes=changed,
            jp2_timer=official[jp['JP2']]['timer'])
        for row in rows:
            row['sfc_core_signal'] = next((s for s, p in sfc.items() if p == row['mega_pad']), None)

    selected = next(c for c in candidates if c['name'] == ADOPTED_CANDIDATE)
    assert selected['metrics']['free_gpio'] == ['D4', 'D13', 'D14', 'D15', 'D16', 'D20', 'D21', 'D39']
    assert selected['metrics']['sfc_connection_changes'] == {'JP2': {'before': 'D3', 'after': 'D7'}}
    fc = {r['signal']: r['mega_pad'] for r in selected['assignments']}

    def place(logical, initial):
        registers = dict(initial)
        for signal, value in logical.items():
            p = port(fc[signal])
            mask = 1 << int(official[fc[signal]]['avr_port'][2])
            registers[p] = (registers.get(p, 0) & ~mask) | (mask if value else 0)
        return registers

    def sample(signal, registers):
        p = official[fc[signal]]['avr_port']
        return (registers[p[:2]] >> int(p[2])) & 1

    # Full address reconstruction, including inactive ROM selection and PB7/PK7 preservation.
    for a in range(32768):
        image = place({'CPU_A' + str(i): (a >> i) & 1 for i in range(15)}, {'PF': 0, 'PK': 0x80})
        assert image['PF'] | ((image['PK'] & 127) << 8) == a
        assert image['PK'] & 0x80
    for a in range(16384):
        image = place({**{'PPU_A' + str(i): (a >> i) & 1 for i in range(14)},
                       'PPU_A13_N': not (a & 0x2000)}, {'PL': 0, 'PB': 0x80})
        assert image['PL'] | ((image['PB'] & 63) << 8) == a
        assert sample('PPU_A13', image) != sample('PPU_A13_N', image)
        assert image['PB'] & 0x80
    # Boolean decode/state construction, not physical timing or mapper validation.
    for a15, m2, rw, old in itertools.product(range(2), range(2), range(2), range(256)):
        image = place(dict(M2=m2, ROMSEL_N=not (m2 and a15), CPU_RW=rw), {'PE': old})
        assert sample('M2', image) == m2 and sample('CPU_RW', image) == rw
        assert (not sample('ROMSEL_N', image)) == bool(m2 and a15)
        assert image['PE'] & 0xC7 == old & 0xC7
    # Demonstrate a register-level intermediate state in the earlier split-port plan.
    old = next(c for c in candidates if c['name'] == 'previous_global')
    assert not old['metrics']['simultaneous_m2_romsel_latch_write']
    transition = dict(split_port_m2_first=[[0, 1], [1, 1], [1, 0]],
                      same_port_latch=[[0, 1], [1, 0]],
                      tuple_order=['M2', 'ROMSEL_N'],
                      physical_skew_modelled=False)
    return dict(status='ADOPTED_GPIO_SCHEMATIC_DONE_PCB_PENDING', adopted_candidate=ADOPTED_CANDIDATE,
                adopted_on=ADOPTED_ON, recommended=selected['name'],
                reference_file=str(REFERENCE.relative_to(ROOT)), candidates=candidates,
                transition_example=transition,
                checks=dict(official_gpio_table=70, variants=6, cpu_address_cases=32768,
                            ppu_address_cases=16384, cpu_control_cases=2048),
                scope='GPIO resource and latch-state model only; no routing, compiled firmware, or electrical validation')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--import-reference', nargs=2, metavar=('ARDUINO_HEADER', 'AVR_HEADER'))
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.import_reference:
        import_reference(*args.import_reference)
    result = review()
    if args.write:
        REPORT.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(dict(status=result['status'], adopted=result['adopted_candidate'],
                          checks=result['checks']), indent=2))
