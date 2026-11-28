import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from validate_fc_sfc_schematic import TARGET,validate

class DualCircuitTests(unittest.TestCase):
    def test_export(self):
        self.assertEqual(validate(),[])

    def test_faults(self):
        for fault in ('old_jp2','bus_short','missing_power','write_bias','audio_connected','jumper_closed','invented_footprint'):
            with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                tree=ET.parse(TARGET)
                def net(name):return next(n for n in tree.findall('./nets/net') if n.get('name').removeprefix('/')==name)
                if fault=='old_jp2':
                    next(n for n in net('EXP_REFRESH_MCU').findall('node') if n.get('ref')=='U1').set('pin','D3')
                if fault=='bus_short':
                    for n in list(net('FC_PPU_D0').findall('node')):net('FC_PPU_D0').remove(n);net('CART_D0').append(n)
                if fault=='missing_power':
                    n=net('+5V');n.remove(next(p for p in n.findall('node') if p.get('ref')=='J3' and p.get('pin')=='31'))
                if fault=='write_bias':
                    n=net('FC_PPU_WR_N');n.remove(next(p for p in n.findall('node') if p.get('ref')=='R11'))
                if fault=='audio_connected':ET.SubElement(net('GND'),'node',ref='J3',pin='45')
                if fault=='jumper_closed':tree.find('./components/comp[@ref="JP2"]/value').text='CLOSED'
                if fault=='invented_footprint':ET.SubElement(tree.find('./components/comp[@ref="J3"]'),'footprint').text='Unverified:FC60'
                path=Path(tmp)/'netlist.xml';tree.write(path)
                self.assertTrue(validate(path))
