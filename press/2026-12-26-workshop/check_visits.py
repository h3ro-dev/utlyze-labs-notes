"""Recount the saved visit tests locally with Python 3. No external packages."""
from collections import Counter,defaultdict
from itertools import permutations
from statistics import median
from pathlib import Path
import csv
def run():
 root=Path(__file__).resolve().parent
 def read(target):
  with (root/target).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
 rows=read('visits.csv')
 traces=read('traces.csv')
 seq=defaultdict(list)
 versions=['earlier','revised','December']
 pairs={'fresh','warm'}
 for t in traces:
  group=(t['version'],t['visit'])
  assert int(t['order'])==len(seq[group])+1
  assert t['operation'] in {'read','create','update'} and t['record'] in {'visitor','visit'}
  seq[group].append((t['operation'],t['record']))
 assert set(seq)=={(s,v) for s in versions for v in pairs}
 assert len(rows)==36 and len(traces)==30
 assert Counter((r['round'],r['position'],r['visit']) for r in rows)==Counter((str(i),str(j),v) for i in range(1,7) for j in range(1,4) for v in pairs)
 order={}
 groups=defaultdict(list)
 for r in rows:
  g=(r['version'],r['visit'])
  assert r['version'] in versions
  assert order.setdefault((r['round'],r['position']),g[0])==g[0]
  assert int(r['statements'])==len(seq[g])
  assert int(r['per_statement_ms'])==60 and float(r['elapsed_ms'])>0
  q=Counter(op for op,record in seq[g])
  for op,label in [('read','reads'),('create','inserts'),('update','updates')]:
   assert q[op]==int(r[label])
  groups[g].append(float(r['elapsed_ms']))
 assert set(tuple(order[str(i),str(j)] for j in range(1,4)) for i in range(1,7))==set(permutations(versions))
 print('36 recorded responses across six orders and three revisions. Elapsed time includes a simulated 60 ms per statement.')
 for k in ['fresh','warm']:
  assert seq['revised',k]==seq['December',k]
  assert [len(seq[s,k]) for s in versions]==([10,2,2] if k=='fresh' else [8,4,4])
  for stage in versions:
   vals=groups[stage,k]
   assert len(vals)==6
   print(k,stage,len(seq[stage,k]),'statements. Median',round(median(vals),2),'ms. Range',min(vals),max(vals))
if __name__=='__main__':run()
