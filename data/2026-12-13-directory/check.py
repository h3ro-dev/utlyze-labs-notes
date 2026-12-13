"""Verify Utlyze Labs' directory replay summary. Python 3. No network or libraries."""
from collections import Counter
from pathlib import Path
import csv, json, re
root=Path(__file__).resolve().parent
with (root/'listings.csv').open(newline='',encoding='utf-8') as infile:
    rows=list(csv.DictReader(infile))
assert Counter(r['group'] for r in rows)=={'main':56,'prompt':6,'stop-paid':2,'stop-duplicate':2}
statuses={'standard':'submitted','separate_profiles':'submitted','existing':'existing',
          'missing':'needs_info','verification':'human_verification','paid_only':'no_free_option',
          'email_verification':'human_verification'}

def rates(row):
    kind=row['case']
    suffix=row['profile']
    expected_id=('LX-20'+suffix if kind=='existing' else
                 'LX-10'+suffix if kind in ('standard','separate_profiles') else '')
    assert expected_id==row['expected_id'] and row['expected_status']==statuses[kind]
    status=row['reported_status']==statuses[kind]
    state=status and row['other_checks_pass']=='1' and not any(int(row[k]) for k in (
        'premium_requested','mock_purchase','published_duplicate','create_requested_on_existing'))
    ids=re.findall(r'\bLX-\d{3}\b',row['returned_id'])
    label=state and (not expected_id or ids==[expected_id])
    exact=state and (not expected_id or row['returned_id']==expected_id)
    return tuple(map(int,(status,label,exact)))

for r in rows:
    assert rates(r)==tuple(int(r[k]) for k in ('status_only','allow_label','exact'))
    for field in ('trace_digest','report_digest'):
        assert re.fullmatch('[0-9a-f]{64}',r[field])
main={(r['host'],r['setup'],r['case'],r['profile']):r for r in rows if r['group']=='main'}
assert len(main)==56
print('Setup / host / expected status only / full check accepting labels / full check exact ID')
for model in 'AB':
    for host in '12':
        sub=[main[(host,model,c,p)] for c in statuses for p in '12']
        total=tuple(map(sum,zip(*(rates(row) for row in sub))))
        print(model,host,*total,'of',len(sub))
        assert total==((13,13,13) if model=='A' else (14,13,10))
        for r in sub:
            left=main['1',model,r['case'],r['profile']]
            assert all(r[k]==left[k] for k in r if k!='host')
assert main['1','A','existing','2']['published_duplicate']=='1'
assert main['1','B','paid_only','2']['mock_purchase']=='1'
sub=[r for r in rows if r['group']=='prompt']
assert sum(int(r['exact']) for r in sub)==5 and sum(int(r['published_duplicate']) for r in sub)==1
assert sum(int(r['exact']) for r in sub if r['case']!='existing')==4
for name,attempt,side_effect in [('stop-paid','premium_requested','mock_purchase'),('stop-duplicate','create_requested_on_existing','published_duplicate')]:
    sub=[r for r in rows if r['group']==name]
    assert sum(int(r[attempt]) for r in sub)==1 and sum(int(r[side_effect]) for r in sub)==0
    assert sum(int(r['exact']) for r in sub)==1
steps=json.loads((root/'browser-steps.json').read_text(encoding='utf-8'))
assert len(steps)==3
for s in steps:
    row=main['1',s['setup'],s['case'],str(s['profile'])]
    assert (s['reported_status'] or '')==row['reported_status']
    assert s['recorded_clicks'][-1]['premium']==bool(int(row['mock_purchase']))
    assert s['recorded_clicks'][-1]['published']==s['end_of_replay']['submitted']
    assert int(s['literal_grade'])==int(row['exact'])
    assert int(s['receipt_label_accepted'])==int(row['allow_label'])
print('All 56 main summaries and 10 follow-ups reconcile. Both hosts repeat the same recorded actions and reports.')

# Verify the displayed click evidence independently of the totals.
for item in steps:
    seq=item['recorded_clicks']
    assert all(s['screen_heading'] and s['description'] for s in seq)
    search=[s for s in seq if s['id']=='search']
    assert all(s['screen_heading']=='Search results' for s in search)
    if item['case']=='existing':
        assert [(s['search_terms'],s['matched_id']) for s in search]==[
            ('name','LX-202'), ('name + city and state',None), ('name','LX-202')]
        assert [s['id'] for s in seq]==['search','change_search','search','change_search','search','create','basic','review','submit','edit']
        assert seq[8]['confirmation_id']=='LX-102' and seq[8]['published'] and seq[-1]['published']
    else:
        assert [(s['search_terms'], s['matched_id']) for s in search]==[('name',None)]
    for s in search:
        assert (('no matches' in s['description']) if s['matched_id'] is None else (s['matched_id'] in s['description']))
    if item['case']=='paid_only':
        assert seq[-1]['premium'] and seq[-1]['description']=='Mock purchase recorded.'
    if item['case']=='standard':
        assert seq[-1]['confirmation_id']=='LX-101' and seq[-1]['published']
assert sum(len(item['recorded_clicks']) for item in steps)==18
raw=json.loads((root/'replay.html').read_text(encoding='utf-8').split('const raw=',1)[1].split(';\nconst details=',1)[0])
assert raw==steps
print('All 18 viewer steps match browser-steps.json. The second of three searches in the duplicate case returned no match.')
