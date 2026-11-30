"""Compare same-net straight distances with saved previous placement 637e9f1."""
from pathlib import Path
import subprocess,tempfile,json,math
import pcbnew as p
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 path=Path(tmp)/'old.kicad_pcb';path.write_bytes(subprocess.check_output(['git','show','637e9f1:hardware/fc_sfc/fc_sfc_dumper.kicad_pcb']))
 old=p.LoadBoard(str(path))
# Match previous physical signals after TP renumbering.
for f in old.GetFootprints():
 mapping={'TP21':'TP23','TP23':'TP21','TP24':'TP27','TP25':'TP26','TP26':'TP24','TP27':'TP25'}
 f.SetReference(mapping.get(f.GetReference(),f.GetReference()))
new=p.LoadBoard(str(ROOT/'hardware/fc_sfc/fc_sfc_dumper.kicad_pcb'))
def metric(board,refs,slot):
 fs={f.GetReference():f for f in board.GetFootprints()};rows={}
 for ref in refs:
  distances=[]
  for pad in fs[ref].Pads():
   net=pad.GetNetname()
   if ref.startswith(('R','TP')) and net in ['/+5V','/GND']:continue
   matches=[q for q in fs[slot].Pads() if q.GetNetname()==net]
   if matches:distances.append(min(math.hypot(p.ToMM(pad.GetPosition().x-q.GetPosition().x),p.ToMM(pad.GetPosition().y-q.GetPosition().y)) for q in matches))
  rows[ref]=round(sum(distances),3)
 return rows
result={}
for group,refs,slot in [('SFC_R',[f'R{i}' for i in range(1,8)],'J1'),('FC_R',[f'R{i}' for i in range(8,14)],'J3'),('FC_TP',[f'TP{i}' for i in range(18,28)],'J3'),('FC_C',['C4','C5','C6'],'J3')]:
 before,after=metric(old,refs,slot),metric(new,refs,slot)
 result[group]={'before':before,'after':after,'before_sum_mm':round(sum(before.values()),3),'after_sum_mm':round(sum(after.values()),3)}
(ROOT/'docs/studies/passive_placement_comparison.json').write_text(json.dumps(result,indent=2)+'\n')
for k,v in result.items():print(k,v['before_sum_mm'],v['after_sum_mm'])
