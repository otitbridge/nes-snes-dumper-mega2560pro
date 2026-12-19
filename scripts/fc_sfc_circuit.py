"""Adopted dual-console circuit specification; SFC C85 stays a reference."""
import csv
from copy import deepcopy
from pathlib import Path
from check_fc_connection_plan import plan
from create_footprints import ASSIGNMENTS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'hardware/fc_sfc'
FC = plan()
with (ROOT / 'hardware/pinmap.csv').open() as f:
    SFC = list(csv.DictReader(f))
RESERVED = {'D8': 'EXP_WR_MCU', 'D7': 'EXP_REFRESH_MCU'}
FP = dict(ASSIGNMENTS)
FP['J3'] = 'FC60_Label_PosY'
FP.update({f'R{i}': 'R_MFS25_P7.62' for i in range(8,14)})
ELECTROLYTIC_FP = 'C_Rubycon_50PX_D5_P2'
FP.update(C3=ELECTROLYTIC_FP, C4='C_Murata_RDER71H104', C5='C_Murata_RDER71H104', C6=ELECTROLYTIC_FP)
FP.update({f'TP{i}': 'TP_Plated_D0.8' for i in range(18,28)})

def fc_net(row):
    if row['connection']=='power': return row['signal']
    if row['connection']=='nc': return None
    return row['sfc_signal'] if row['sfc_signal']!='FC only' else 'FC_'+row['signal']

FC_TP = ['M2','ROMSEL_N','CPU_RW','IRQ_N','PPU_WR_N','PPU_RD_N',
         'CIRAM_A10','CIRAM_CE_N','PPU_A0','PPU_D0']
FC_BY_SIGNAL = {r['signal']:r for r in FC}
BASE_TP = ['+5V','GND','CART_RD_N','CART_CS_N','CART_RESET_N','CART_WR_N',
           'CART_A0','CART_A8','CART_A16','CART_D0','CART_D7',
           'MASTER_CLK','CPU_CLK','CIC_CLK','CIC_DATA_1','CIC_RESET','CIC_DATA_0']
TP_NETS = BASE_TP + [fc_net(FC_BY_SIGNAL[s]) for s in FC_TP]

def bom_rows():
    with (ROOT/'hardware/bom.csv').open() as f:
        rows=list(csv.DictReader(f))
    templates={r['ref']:r for r in rows}
    for r in rows:
        if r['ref']=='U1': r['notes']=r['notes'].replace('41 connected / 45 NC','64 connected / 22 NC')
        if r['ref']=='PCB1':
            r.update(value='4 layers; 100x100mm concept; 1.6mm proposal',status='DUAL_PCB_NOT_CREATED',
                     notes='C100 concept only; FC physical fit and exclusive insertion unverified; no manufacturing approval')
    for signal in ['ROMSEL_N','CPU_RW','PPU_RD_N','PPU_WR_N','M2','IRQ_N']:
        r=FC_BY_SIGNAL[signal]; item=deepcopy(templates['R1'])
        item.update(ref=r['bias_ref'],net_1=r['bias_rail'],net_2=fc_net(r),placement='J3-'+str(r['fc_pin']))
        rows.append(item)
    for ref,template,where in [('C4','C1','J3-30'),('C5','C2','J3-31'),('C6','C3','J3 supply branch')]:
        item=deepcopy(templates[template]);item.update(ref=ref,placement=where);rows.append(item)
    for item in rows:
        if item['ref'] in ('C3', 'C6'):
            item.update(tolerance='20%', min_voltage_V='50', dielectric='Aluminum electrolytic',
                        status='PART_SELECTED_FOOTPRINT_ASSIGNED_FIT_PENDING',
                        notes=f'Rubycon 50PX4R7MEFC5X11; Akizuki 117895; 4.7uF 50V; diameter 5mm height 11mm; {ELECTROLYTIC_FP}; pitch 2mm; pad 1 +5V (+); pad 2 GND (-)')
    item=deepcopy(templates['J1'])
    item.update(ref='J3',value='FC 60 contacts',status='FOOTPRINT_ASSIGNED_PLACEMENT_PENDING',
                notes='User measured 83.3x9.3x14.6mm; pins 0.6x0.1mm length 4.6mm; pitch 2.54 row 5.08 drill 0.762 pad 1.524; label +Y library convention; PCB rotation pending; body transverse centering user confirmed')
    rows.append(item)
    for i,signal in enumerate(FC_TP,18):
        item=deepcopy(templates['TP12'])
        item.update(ref='TP'+str(i),value='FC '+signal,net_1=fc_net(FC_BY_SIGNAL[signal]),placement='FC area; pending')
        rows.append(item)
    return rows

def export_tables():
    OUT.mkdir(parents=True,exist_ok=True)
    rows=bom_rows()
    with (OUT/'bom.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows)
    fields=['connector','pin','signal','net','connection','mega_pin','avr_port','reservation']
    table=[]
    for r in SFC:
        table.append(dict(connector='J1',pin=r['slot_pin'],signal=r['signal'],
                          net='' if r['connection']=='nc' else r['signal'],connection=r['connection'],
                          mega_pin=r['mega_pin'],avr_port=r['avr_port'],reservation=r['reservation']))
    for r in FC:
        table.append(dict(connector='J3',pin=r['fc_pin'],signal=r['signal'],net=fc_net(r) or '',
                          connection=r['connection'],mega_pin=r['mega_pad'],avr_port=r['avr_port'],reservation=''))
    for ref,pad,avr,net in [('JP1','D8','PH5','EXP_WR_MCU'),('JP2','D7','PH4','EXP_REFRESH_MCU')]:
        table.append(dict(connector=ref,pin=1,signal=net,net=net,connection='reservation_mcu',
                          mega_pin=pad,avr_port=avr,reservation='OPEN; no header or shunt'))
    with (OUT/'pinmap.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(table)
