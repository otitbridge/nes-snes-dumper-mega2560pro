import sys
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from validate_schematic import ROOT,validate

class SchematicTests(unittest.TestCase):
    def test_export(self):
        self.assertEqual(validate(ROOT/'hardware/schematic/reports/netlist.xml'),[])

    def test_wiring_faults(self):
        for case in ('write_pin','missing_node','short','value','footprint','nc','icsp','power_duplicate'):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as tmp:
                tree=ET.parse(ROOT/'hardware/schematic/reports/netlist.xml')
                nets=tree.findall('./nets/net')
                wr=next(n for n in nets if n.get('name').endswith('CART_WR_N'))
                if case=='write_pin': ET.SubElement(wr,'node',ref='U1',pin='D8')
                if case=='missing_node':wr.remove(wr.find('node'))
                if case=='icsp': ET.SubElement(wr,'node',ref='U1',pin='MISO')
                if case=='power_duplicate':
                    power=next(n for n in nets if n.get('name').endswith('+5V'))
                    power.remove(next(n for n in power.findall('node') if n.get('ref')=='U1' and n.get('pin')=='5V3'))
                if case=='short':
                    other=next(n for n in nets if n.get('name').endswith('CART_RD_N'))
                    node=other.find('node');other.remove(node);wr.append(node)
                if case=='value':tree.find('./components/comp[@ref="R3"]/value').text='1k'
                if case=='footprint':ET.SubElement(tree.find('./components/comp[@ref="U1"]'),'footprint').text='Unverified:Board'
                if case=='nc':
                    net=next(n for n in nets if any(x.get('ref')=='J1' and x.get('pin')=='1' for x in n.findall('node')))
                    ET.SubElement(net,'node',ref='U1',pin='D8')
                path=Path(tmp)/'net.xml';tree.write(path)
                self.assertTrue(validate(path))
