"""Paired, warm exact filename-set search. Writes only to a new temporary directory."""
from pathlib import Path
from time import perf_counter_ns
from datetime import datetime
import argparse, hashlib, json, os, platform, random, statistics, subprocess, tempfile
def sha(b):return hashlib.sha256(b).hexdigest()
def vocab(prefix,n):return prefix+'-'+sha(f"{prefix}-{n}".encode())[:12]
def phrase(n):return vocab('Receipt',n)
N=8192
SIZE=8192
COUNTS=(0,1,8,64,512,4096,8192)
NQ=6
SEED=42601
def build(folder):
    rng=random.Random(SEED)
    queries=[(phrase(i),k) for i,k in enumerate(k for k in COUNTS for _ in range(NQ))]
    corpus=hashlib.sha256()
    tags=[[] for _ in range(N)]
    for term,k in queries:
        for n in rng.sample(range(N),k):
            tags[n].append(term if n%2 else term.upper())
    for n,taglist in enumerate(tags):
        f=folder/f'{n//128:02d}'/f'{n:04d}.txt'
        if not f.parent.exists():f.parent.mkdir()
        header=(vocab('Work',n)+'\n'+'\n'.join(taglist)+'\n').encode('ascii')
        body='\n'.join(f'queue {i:03} | step {n%31:02} | request {vocab("Job",i+256*n)} | worker {n%11} | confirmed' for i in range(170)).encode('ascii')
        b=(header+body)[:SIZE-1]+b'\n'
        assert len(b)==SIZE
        f.write_bytes(b)
        corpus.update(b)
    return queries,corpus.hexdigest()
def run(cmd,stdin=None):
    start=perf_counter_ns()
    p=subprocess.run(cmd, input=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    dt=round((perf_counter_ns()-start)/1e6,4)
    if p.returncode and not (cmd[0]=='rg' and p.returncode==1 and not p.stderr):
        raise RuntimeError((cmd,p.returncode,p.stderr[:250]))
    if p.stderr:raise RuntimeError(p.stderr[:220])
    return dt,p.stdout
def measure(idx,repeat):
    date=datetime.now().astimezone().isoformat(timespec='seconds')
    with tempfile.TemporaryDirectory(prefix='search-study-') as tmp:
        root=Path(tmp)
        docs=root/'receipts'
        db=root/'index'
        db.mkdir()
        docs.mkdir()
        queries,digest=build(docs)
        start=perf_counter_ns()
        paths=sorted(docs.rglob('*.txt'))
        data=''.join(f'{p}\n' for p in paths).encode()
        walk=round((perf_counter_ns()-start)/1e6,4)
        elapsed,out=run([idx,'build',db,'d', '4','1048576'],data)
        stats=json.loads(out)
        assert (stats['files'],stats['bytes'])==(N,N*SIZE),stats
        rows=[]
        rng=random.Random(9917)
        def compare(term,k,i,reverse):
            cmds=[('scan',['rg','--no-config','--hidden','--no-ignore','-l','-i','-F','--',term,docs]),('index',[idx,'ask',db,term])]
            if reverse:cmds.reverse()
            r=dict(query=term,expected=k,round=i,first=cmds[0][0])
            paths={}
            for name,cmd in cmds:
                dt,b=run(cmd)
                lines=b.decode().splitlines()
                paths[name]=set(lines)
                r[name+'_ms']=dt
                r[name+'_hits']=len(paths[name])
                assert len(paths[name])==len(lines)==k,(name,k,len(paths[name]),len(lines),lines[:1])
            assert paths['scan']==paths['index']
            r['match_sha256']=sha(''.join(str(Path(p).relative_to(docs))+'\n' for p in sorted(paths['scan'])).encode())
            return r
        for j,k in enumerate(COUNTS):
            compare(*queries[j*NQ],0,j%2==0)
        for i in range(1,repeat+1):
            items=list(enumerate(queries))
            rng.shuffle(items)
            rows.extend(compare(q,k,i,(ix+i)%2==0) for ix,(q,k) in items)
        return dict(schema='search-study-v1',started=date,platform=platform.system(),os_version=platform.mac_ver()[0],cpu=subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),python=platform.python_version(),rg=subprocess.check_output(['rg','--version'],text=True).splitlines()[0],binary_sha256=sha(idx.read_bytes()),corpus_sha256=digest,seed=SEED,files=N,bytes_per_file=SIZE,walk_ms=walk,build_ms=elapsed,stats=stats,pairs=rows)
def summarize(d):
    p=d['pairs']
    print({k:v for k,v in d.items() if k!='pairs'})
    print('matches, n, scan-med, index-med, ratio of medians, indexed wins')
    for k in list(COUNTS)+['all']:
        a=[r for r in p if k=='all' or r['expected']==k]
        x,y=[statistics.median(r[f'{s}_ms'] for r in a) for s in ('scan','index')]
        print(k,len(a),round(x,2),round(y,2),round(x/y,2),sum(r['scan_ms']>r['index_ms'] for r in a))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--engine',type=Path,required=True)
    ap.add_argument('--save',type=Path,required=True)
    ap.add_argument('--repeat',type=int,default=4)
    a=ap.parse_args()
    d=measure(a.engine,a.repeat)
    a.save.write_text(json.dumps(d,indent=2)+'\n')
    summarize(d)
