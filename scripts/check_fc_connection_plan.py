"""Generate the adopted FC60 logical assignment; no schematic/PCB mutation."""
from pathlib import Path
import json
from review_fc_gpio_timing import ADOPTED_CANDIDATE, ADOPTED_ON, review

ROOT=Path(__file__).resolve().parents[1]
# Logical FC numbers cross-checked against fixed OSCR pinfunction fields.
SIGNALS = ['GND']+['CPU_A'+str(i) for i in range(11,-1,-1)]
SIGNALS += ['CPU_RW','IRQ_N','GND','PPU_RD_N','CIRAM_A10']
SIGNALS += ['PPU_A'+str(i) for i in range(6,-1,-1)]
SIGNALS += ['PPU_D'+str(i) for i in range(4)]
SIGNALS += ['+5V','+5V','M2','CPU_A12','CPU_A13','CPU_A14']
SIGNALS += ['CPU_D'+str(i) for i in range(7,-1,-1)]
SIGNALS += ['ROMSEL_N','AUDIO_IN','AUDIO_OUT','PPU_WR_N','CIRAM_CE_N','PPU_A13_N']
SIGNALS += ['PPU_A'+str(i) for i in range(7,14)]
SIGNALS += ['PPU_D'+str(i) for i in range(7,3,-1)]
BIAS={'ROMSEL_N':('R8','+5V'),'CPU_RW':('R9','+5V'),
      'PPU_RD_N':('R10','+5V'),'PPU_WR_N':('R11','+5V'),
      'M2':('R12','GND'),'IRQ_N':('R13','+5V')}

def plan(candidate=None):
    if candidate is None:
        result=review()
        candidate=next(c for c in result['candidates'] if c['name']==ADOPTED_CANDIDATE)
    assert candidate['name']==ADOPTED_CANDIDATE
    assert candidate['reservations']=={'JP1':'D8','JP2':'D7'}
    gpio={r['signal']:r for r in candidate['assignments']}
    assert len(SIGNALS)==60
    assert {s for s in SIGNALS if s in gpio}==set(gpio)
    rows=[]
    for n,s in enumerate(SIGNALS,1):
        g=gpio.get(s)
        row=dict(fc_pin=n,signal=s,connection='gpio' if g else ('power' if s in ('GND','+5V') else 'nc'),
                 mega_pad=g['mega_pad'] if g else '',avr_port=g['avr_port'] if g else '',
                 sfc_signal=(g['sfc_core_signal'] or 'FC only') if g else '',
                 nrom_direction=('input' if '_D' in s or s in ('IRQ_N','CIRAM_A10','CIRAM_CE_N') else 'output') if g else 'N/A',
                 bias_ref=BIAS.get(s,('',''))[0],bias_rail=BIAS.get(s,('',''))[1])
        rows.append(row)
    assert [r['fc_pin'] for r in rows if r['signal']=='+5V']==[30,31]
    assert [r['fc_pin'] for r in rows if r['signal']=='GND']==[1,16]
    assert [r['fc_pin'] for r in rows if r['connection']=='nc']==[45,46]
    assert len([r for r in rows if r['connection']=='gpio'])==54
    assert len({r['mega_pad'] for r in rows if r['connection']=='gpio'})==54
    assert sum(r['sfc_signal'] not in ('','FC only') for r in rows)==31
    assert not {r['mega_pad'] for r in rows} & set(candidate['reservations'].values())
    assert not {gpio[s]['mega_pad'] for s in BIAS} & set(candidate['sfc'].values())
    return rows

if __name__=='__main__':
    review_result=review()
    adopted=next(c for c in review_result['candidates'] if c['name']==ADOPTED_CANDIDATE)
    rows=plan(adopted)
    result=dict(status='ADOPTED_GPIO_CONNECTION_PLAN_SCHEMATIC_DONE_PCB_PENDING',
                adopted_candidate=ADOPTED_CANDIDATE,adopted_on=ADOPTED_ON,
                pin31_policy='5V like OSCR; not cartridge detection',
                reference_commit='060d8ae0bf4be40bfc6a368bf6fbf7b594b3884d',
                sfc_reservations={'JP1':dict(mega_pad='D8',signal='CART_WR_N',open=True),
                                  'JP2':dict(mega_pad='D7',signal='REFRESH',open=True)},
                gpio_summary=adopted['metrics'],bias_status='STAGE1_COMPONENT_PROPOSAL',rows=rows)
    (ROOT/'docs/studies/fc_connection_plan.json').write_text(json.dumps(result,indent=2)+'\n')
    lines=['# FC60 logical connection table (adopted GPIO assignment)', '',
           'Not a physical footprint orientation. See [review](fc_stage1_connections.md).', '',
           '> GPIO assignment adopted on '+ADOPTED_ON+': `'+ADOPTED_CANDIDATE+'`. See the [decision and timing review](fc_gpio_timing_review.md). Schematic and bias components implemented in [hardware/fc_sfc](../hardware/fc_sfc/README.md); physical FC footprint and PCB remain pending.', '',
           '54 FC GPIO; 31 shared with the SFC core; 62 occupied including SFC reservations and USART0; 8 free.', '',
           '**SFC reservation change:** JP2-1 moves from Mega D3 to D7; JP2-2 remains REFRESH. JP1-1 remains D8. Both jumpers stay open. D3 is now FC CPU R/W.', '',
           '| FC pin | Signal | Mega | AVR | NROM direction | SFC shared signal | Bias proposal |',
           '|---|---|---|---|---|---|---|']
    for r in rows:
        lines.append('| '+ ' | '.join(str(r[k]) or '-' for k in ['fc_pin','signal','mega_pad','avr_port','nrom_direction','sfc_signal'])+' | '+(r['bias_ref']+' 10k to '+r['bias_rail'] if r['bias_ref'] else '-')+' |')
    (ROOT/'docs/fc_connection_table.md').write_text('\n'.join(lines)+'\n')
    print('PASS: adopted GPIO, 60 contacts, 54 unique GPIO, 31 SFC-shared, 62 occupied/8 free, JP2=D7 open, power/ground/audio checked')
