"""Exact literal searches on three fixed public checkouts, with warm caches."""
from pathlib import Path
import json,random,sys,tempfile,subprocess,statistics as st,hashlib
from datetime import datetime
from time import perf_counter_ns
from search_study import sha,run
terms=['request_id','task_id','session_id','conversation_id','workspace','stale','replay','retry','sqlite','checkpoint','daemon','queue','reconcile','cost','merge','thread','agent','cache','log','user','return','true','port','the']
extensions=set('c cpp css go h html js jsx java json md mjs py rs sh sql ts tsx txt yaml yml'.split())
repos={'borg':'h3ro-dev/borg','user-lab':'h3ro-dev/user-lab','plimsoll':'CryptoJym/plimsoll'}
def compare(idx,source):
    date=datetime.now().astimezone().isoformat(timespec='seconds')
    with tempfile.TemporaryDirectory(prefix='public-search-study-') as tmp:
        root=Path(tmp)
        docs=root/'docs'
        db=root/'index'
        db.mkdir()
        stats={}
        truth={q:set() for q in terms}
        for name,slug in repos.items():
            p=source/name
            def git(*args):return subprocess.check_output(['git','-C',str(p),*args])
            assert not git('status','--porcelain')
            digest=hashlib.sha256()
            count=size=0
            for b in sorted(git('ls-files','-z').split(b'\0')):
                if not b:continue
                rel=b.decode('utf8')
                f=p/rel
                if f.suffix[1:].lower() not in extensions or f.is_symlink() or not f.is_file() or not 0<f.stat().st_size<=1048576:continue
                data=f.read_bytes()
                if b'\0' in data:continue
                target=docs/name/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(data)
                digest.update(b+b'\0'+sha(data).encode()+b'\n')
                count+=1
                size+=len(data)
                lower=data.lower()
                for q in terms:
                    if q.encode() in lower:truth[q].add(str(target))
            stats[slug]=dict(sha=git('rev-parse','HEAD').decode().strip(),files=count,bytes=size,hash=digest.hexdigest())
        start=perf_counter_ns()
        paths=sorted(p for p in docs.rglob('*') if p.is_file())
        data=''.join(f'{p}\n' for p in paths).encode()
        walk=round((perf_counter_ns()-start)/1e6,4)
        elapsed,out=run([idx,'build',db,'d', '4','1048576'],data)
        result=json.loads(out)
        assert result['files']==len(paths),result
        rows=[]
        rng=random.Random(885)
        for i in range(5):
            items=list(enumerate(terms))
            rng.shuffle(items)
            for n,q in items:
                cmd=[('scan',['rg','--no-config','--no-unicode','--hidden','--no-ignore','-l','-i','-F','--',q,docs]),('index',[idx,'ask',db,q])]
                if (i+n)%2==0:cmd.reverse()
                r=dict(query=q,round=i,first=cmd[0][0],expected=len(truth[q]))
                for key,c in cmd:
                    ms,b=run(c)
                    lines=b.decode().splitlines()
                    hits=set(lines)
                    assert hits==truth[q],(q,key,len(truth[q]),len(hits),list(hits^truth[q])[:2])
                    r[key+'_ms']=ms
                    r[key+'_hits']=len(hits)
                    r[key+'_duplicates']=len(lines)-len(hits)
                r['match_sha256']=sha(''.join(str(Path(p).relative_to(docs))+'\n' for p in sorted(truth[q])).encode())
                if i:rows.append(r)
        return dict(schema='source-search-v1',started=date,platform=sys.platform,cpu=subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip(),rg=subprocess.check_output(['rg','--version'],text=True).splitlines()[0],binary_sha256=sha(idx.read_bytes()),repos=stats,walk_ms=walk,build_ms=elapsed,stats=result,pairs=rows)
if __name__=='__main__':
    r=compare(Path(sys.argv[1]),Path(sys.argv[2]))
    Path(sys.argv[3]).write_text(json.dumps(r,indent=2)+'\n')
    print(r['stats'],r['walk_ms'],r['build_ms'])
    for q in terms+['overall']:
        rows=[v for v in r['pairs'] if q=='overall' or v['query']==q]
        print(q,len(rows),rows[0]['expected'],*[round(st.median(v[f'{k}_ms'] for v in rows),2) for k in ['scan','index']],sum(v['scan_ms']>v['index_ms'] for v in rows))
