"""Offline stage-1 checks. Standard-library only; no electrical validation."""
import csv
import hashlib
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HANDOFF = 'SFC_ROM_Dumper_Mega2560Pro_Codex_Handoff_v0.1_2026-11-15.md'
SHA = 'b2bc17b3d3f8caddffa4f210f7ea4efe5c5a7907'
BIAS = {23: ('R1', '+5V', 'HIGH'), 49: ('R2', '+5V', 'HIGH'),
        54: ('R3', '+5V', 'HIGH'), 26: ('R4', 'GND', 'LOW'),
        25: ('R5', '+5V', 'HIGH'), 56: ('R6', 'GND', 'LOW'),
        57: ('R7', 'GND', 'LOW')}


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def validate(root=ROOT):
    errors = []

    def check(ok, message):
        if not ok:
            errors.append(message)

    pins = read_csv(root / 'hardware/pinmap.csv')
    bom = read_csv(root / 'hardware/bom.csv')
    doc = (root / HANDOFF).read_text()
    pcb = (root / 'hardware/reference/oscr_snes_adapter.kicad_pcb').read_bytes()
    check(hashlib.sha1(b'blob ' + str(len(pcb)).encode() + b'\0' + pcb).hexdigest() == SHA,
          'OSCR reference blob SHA mismatch')
    footprint = next(x for x in pcb.decode().split('\n  (footprint ')
                     if '(fp_text reference "J3"' in x)
    upstream = {int(n): net for n, net in re.findall(
        r'\(pad "(\d+)"[\s\S]*?\(net \d+ "([^"]+)"\)', footprint)}
    check(set(upstream) == set(range(1, 63)), 'Reference must contain 62 pads')
    section = doc.split('## 7. ')[1].split('## 8. ')[0]
    expected = {}
    for line in section.splitlines():
        if re.match(r'\| \d+ ', line):
            n, signal, dest, _ = [x.strip() for x in line.split('|')[1:-1]]
            expected[int(n)] = (signal.split(' / ')[0], dest)
    check(set(expected) == set(range(1, 63)), 'Handoff must contain 62 pins')
    check(sorted(int(p['slot_pin']) for p in pins) == list(range(1, 63)),
          'Pin numbers must be exactly 1..62 without duplicates')
    gpio = [p for p in pins if p['connection'] == 'gpio']
    check(len(gpio) == 35, 'Expected 35 GPIO')
    for key in ('mega_pin', 'arduino_number', 'avr_port'):
        check(len(set(p[key] for p in gpio)) == len(gpio), f'Duplicate GPIO {key}')
    for p in pins:
        n = int(p['slot_pin'])
        if n not in expected:
            continue
        signal, dest = expected[n]
        net = 'CART_' + signal if re.fullmatch(r'[AD]\d+|RD_N|CS_N|RESET_N|WR_N', signal) else signal
        check(p['signal'] == net, f'Pin {n}: signal mismatch')
        m = re.search(r'Mega ([AD]\d+)／(P[A-Z]\d)', dest)
        kind = 'gpio' if m else 'nc' if dest == 'NC' else 'power' if dest in ('GND', '+5V') else 'fixed'
        if n in (1,24,33,55):kind='reserved'
        check(p['connection'] == kind, f'Pin {n}: connection mismatch')
        mega, port = m.groups() if m else ('', '')
        number = str(int(mega[1:]) + (54 if mega.startswith('A') else 0)) if mega else ''
        direction = ('input' if re.fullmatch(r'CART_D\d+', net) else 'output') if m else 'none'
        for key, value in [('mega_pin', mega), ('avr_port', port), ('arduino_number', number),
                           ('mcu_direction', direction), ('internal_pullup', 'disabled' if direction == 'input' else 'N/A')]:
            check(p[key] == value, f'Pin {n}: {key} mismatch')
        bias = BIAS.get(n, ('', '', 'UNSPECIFIED' if m else 'N/A'))
        check(tuple(p[k] for k in ('bias_ref', 'bias_rail', 'reset_level')) == bias,
              f'Pin {n}: bias mismatch')
        if m:
            check(mega == upstream[n], f'Pin {n}: differs from OSCR GPIO')
            check(mega not in ('D0', 'D1', 'D8', 'D16'), f'Pin {n}: reserved pin')
        if kind == 'power':
            check(upstream[n] == ('VCC' if net == '+5V' else 'GND'), f'Pin {n}: power mismatch')
        # Fixed and NC connections deliberately differ from upstream (see sources.md).
    check({int(p['slot_pin']) for p in pins if p['signal'] == '+5V'} == {27, 58}, '5V pins')
    check({int(p['slot_pin']) for p in pins if p['signal'] == 'GND'} == {5, 36}, 'GND pins')
    check({p['signal'] for p in gpio if p['signal'].startswith('CART_A')} == {f'CART_A{i}' for i in range(24)}, 'Address bus')
    check({p['signal'] for p in gpio if p['mcu_direction'] == 'input'} == {f'CART_D{i}' for i in range(8)}, 'Data bus')
    check(len({r['ref'] for r in bom}) == len(bom), 'Duplicate BOM references')
    parts = {r['ref']: r for r in bom}
    rc = [r for r in bom if r['category'] in ('resistor', 'capacitor')]
    check({r['ref'] for r in rc} == {f'R{i}' for i in range(1, 8)} | {'C1', 'C2', 'C3'}, 'Passive component set')
    for r in rc:
        ref = r['ref']
        for key, value in [('quantity', '1'), ('unit', 'piece'), ('package', 'THT_LEADED'),
                           ('assembly', 'HAND'), ('supplier', '秋月電子'), ('status', 'VALUE_FIXED_PART_UNSELECTED')]:
            check(r[key] == value, f'{ref}: {key} mismatch')
        if ref.startswith('R'):
            n, (_, rail, _) = next((n, b) for n, b in BIAS.items() if b[0] == ref)
            net = next(p['signal'] for p in pins if int(p['slot_pin']) == n)
            check(r['category'] == 'resistor' and r['value'] == '10k' and r['tolerance'] == '1%' and float(r['min_power_W']) >= .125, f'{ref}: resistor specification')
            check({r['net_1'], r['net_2']} == {net, rail} and r['placement'] == f'J1-{n}', f'{ref}: connection')
        else:
            check(r['category'] == 'capacitor' and r['value'] == ('4.7uF' if ref == 'C3' else '100nF') and r['dielectric'] == ('X7R/X7S' if ref == 'C3' else 'X7R') and float(r['min_voltage_V']) >= 16, f'{ref}: capacitor specification')
            check({r['net_1'], r['net_2']} == {'+5V', 'GND'}, f'{ref}: connection')
            check(r['placement'] == {'C1': 'J1-27', 'C2': 'J1-58', 'C3': 'J1-near'}[ref], f'{ref}: placement')
    reservations={1:'TP12',57:'TP13',56:'TP14',24:'TP15',25:'TP16',55:'TP17',54:'JP1:2',33:'JP2:2'}
    for p in pins:check(p.get('reservation')==reservations.get(int(p['slot_pin']),''),'Reservation mismatch '+p['slot_pin'])
    for ref,left,right in [('JP1','EXP_WR_MCU','CART_WR_N'),('JP2','EXP_REFRESH_MCU','REFRESH')]:
        r=parts.get(ref,{})
        check((r.get('net_1'),r.get('net_2'),r.get('status'),r.get('value'))==(left,right,'OPEN_NO_SHUNT','OPEN_2PIN'),ref+': open header specification')
    for n,net in enumerate(['MASTER_CLK','CPU_CLK','CIC_CLK','CIC_DATA_1','CIC_RESET','CIC_DATA_0'],12):
        r=parts.get('TP'+str(n),{})
        check(r.get('net_1')==net and r.get('net_2')=='' and r.get('status')=='PAD_ONLY','Expansion point '+str(n))
    check(set(parts) == {f'R{i}' for i in range(1, 8)} | {'C1', 'C2', 'C3', 'U1', 'J1', 'J2_GROUP', 'U1_HEADERS', 'PCB1', 'TP_GROUP', 'MECHANICAL', 'USB_CABLE', 'JP1','JP2'} | {f'TP{i}' for i in range(12,18)}, 'BOM inventory')
    return errors


if __name__ == '__main__':
    try:
        issues = validate()
    except (ValueError, KeyError, IndexError, StopIteration, OSError) as exc:
        issues = [f'Invalid or missing input: {exc}']
    for issue in issues:
        print('FAIL:', issue)
    if not issues:
        print('PASS: 62 pins, 35 GPIO, fixed OSCR reference, power, bias and THT BOM')
    sys.exit(bool(issues))
