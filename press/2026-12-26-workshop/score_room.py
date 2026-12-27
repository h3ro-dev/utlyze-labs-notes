"""Score anonymous workshop slips. Local Python 3, standard library only."""
from pathlib import Path
from collections import Counter
import argparse, csv, re

COLUMNS='ticket order before_net before_missed before_limit after_net after_missed after_limit'.split()
def forms():
    with Path(__file__).with_name('data').joinpath('test.csv').open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    groups={}
    for side,n in [('A',0),('B',1)]:
        counts=Counter(r['change'] for r in rows if int(r['id'][1:3])%2==n)
        assert sum(counts.values())==42
        groups[side]=(counts['recovered']-counts['lost'],counts['lost']+counts['both_wrong'],'N')
    assert groups=={'A':(11,1,'N'),'B':(8,4,'N')}
    return groups

def parse(values,line):
    v=tuple(x.strip().upper() for x in values)
    if not any(v):return None
    if not all(v):return 'partial'
    if any(not re.fullmatch(r'[+-]?[0-9]{1,4}',x) for x in v[:2]) or v[2] not in ('Y','N'):
        raise ValueError(f'Line {line} needs two whole numbers and Y or N.')
    return (int(v[0]),int(v[1]),v[2])

def analyze(source):
    key=forms()
    reader=csv.reader(source)
    if next(reader,None)!=COLUMNS:raise ValueError('Use the eight columns from room.csv in order.')
    seen=set()
    paired=[]
    missing=Counter()
    for line,row in enumerate(reader,2):
        if not row or not any(x.strip() for x in row):continue
        if len(row)!=8:raise ValueError(f'Line {line} needs eight columns.')
        ticket=row[0].strip()
        order=row[1].strip().upper()
        if ticket in seen or not re.fullmatch(r'[0-9]{1,6}',ticket) or int(ticket)==0 or str(int(ticket))!=ticket or order not in ('AB','BA'):
            raise ValueError(f'Line {line} needs a unique positive ticket number without leading zeros and AB or BA.')
        seen.add(ticket)
        a=parse(row[2:5],line)
        b=parse(row[5:],line)
        if a is None and b is None:missing['blank pair']+=1
        elif 'partial' in (a,b):missing['partial slip']+=1
        elif a is None:missing['missing first']+=1
        elif b is None:missing['missing second']+=1
        else:
            grade=lambda v,form:tuple(c==d for c,d in zip(v,key[form]))
            paired.append((order,grade(a,order[0]),grade(b,order[1])))
    return len(seen),paired,missing

def report(source):
    total,pairs,lost=analyze(source)
    print(f'Tickets entered {total} · complete pairs {len(pairs)} · excluded {total-len(pairs)}')
    for key,n in sorted(lost.items()):print(key,n)
    if not pairs:
        print('No matched results yet. Only score paired, fully answered slips.')
        return
    for label in ['All','AB','BA']:
        p=[(a,b) for order,a,b in pairs if label in ('All',order)]
        if not p:continue
        before=sum(all(a) for a,b in p)
        after=sum(all(b) for a,b in p)
        change=Counter((all(a),all(b)) for a,b in p)
        print(f'{label} · all three correct {before}/{len(p)} before, {after}/{len(p)} after · {(after-before)/len(p)*100:+.1f} percentage points')
        print(f'Gained {change[False,True]} · lost {change[True,False]} · both passed {change[True,True]} · neither passed {change[False,False]}')
        for j,item in enumerate(('net','missed','scope')):
            print(f'{item}  {sum(a[j] for a,b in p)}/{len(p)} to {sum(b[j] for a,b in p)}/{len(p)}')
    print('Descriptive paired results for respondents only. Order, practice, missing slips and form difficulty may affect the difference.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('csv',nargs='?',type=Path,default=Path(__file__).with_name('room.csv'))
    args=cli.parse_args()
    try:
        with args.csv.open(encoding='utf-8-sig',newline='') as f:report(f)
    except (OSError,ValueError) as exc:cli.error(str(exc))
