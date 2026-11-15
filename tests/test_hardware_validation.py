"""Mutate copies of the actual inputs; never edit project artifacts."""
import csv
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from validate_hardware import ROOT, HANDOFF, validate


class ValidationTests(unittest.TestCase):
    def test_baseline(self):
        self.assertEqual(validate(), [])

    def test_faults_are_rejected(self):
        cases = [
            ('hardware/pinmap.csv', lambda r: r.pop()),
            ('hardware/pinmap.csv', lambda r: r.append(dict(r[0]))),
            ('hardware/pinmap.csv', lambda r: r[18].update(mega_pin='D0')),
            ('hardware/pinmap.csv', lambda r: r[53].update(connection='gpio', mega_pin='D8', arduino_number='8', avr_port='PH5', mcu_direction='output')),
            ('hardware/pinmap.csv', lambda r: r[18].update(mcu_direction='output')),
            ('hardware/pinmap.csv', lambda r: r[0].update(connection='power')),
            ('hardware/pinmap.csv', lambda r: r[26].update(signal='GND')),
            ('hardware/pinmap.csv', lambda r: r[22].update(bias_rail='GND')),
            ('hardware/bom.csv', lambda r: r[0].update(value='1k')),
            ('hardware/bom.csv', lambda r: r[0].update(net_2='CART_WR_N')),
            ('hardware/bom.csv', lambda r: r[9].update(value='100uF')),
            ('hardware/bom.csv', lambda r: r[0].update(package='0805')),
        ]
        for file, mutate in cases:
            with self.subTest(file=file, mutation=cases.index((file, mutate))):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    shutil.copytree(ROOT / 'hardware', root / 'hardware')
                    shutil.copy(ROOT / HANDOFF, root / HANDOFF)
                    path = root / file
                    with path.open(newline='') as f:
                        reader = csv.DictReader(f)
                        fields, rows = reader.fieldnames, list(reader)
                    mutate(rows)
                    with path.open('w', newline='') as f:
                        writer = csv.DictWriter(f, fieldnames=fields)
                        writer.writeheader()
                        writer.writerows(rows)
                    self.assertTrue(validate(root))

    def test_reference_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / 'hardware', root / 'hardware')
            shutil.copy(ROOT / HANDOFF, root / HANDOFF)
            with (root / 'hardware/reference/oscr_snes_adapter.kicad_pcb').open('a') as f:
                f.write('\n')
            self.assertIn('OSCR reference blob SHA mismatch', validate(root))


if __name__ == '__main__':
    unittest.main()
