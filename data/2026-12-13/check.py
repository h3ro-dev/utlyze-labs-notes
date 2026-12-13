"""Recount the published rows. Run with Python 3.9+ from the unzipped directory."""
import csv
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

home = Path(__file__).resolve().parent

def read(file):
    with (home / file).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))

def total(rows, field):
    return sum(int(r[field]) for r in rows)

def sets(rows, keys):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys.split())].append(row)
    return groups

def transitions(rows, keys, mode, first, second, field="passed"):
    results = Counter()
    for group in sets(rows, keys).values():
        entries = {r[mode]:r for r in group}
        assert len(entries) == len(group)
        a,b = entries[first][field],entries[second][field]
        if a and b:
            results[(int(a),int(b))] += 1
    return [results[k] for k in [(1,1),(1,0),(0,1),(0,0)]]

print("Pairs are listed as pass both / loss / gain / fail both")
shifts = read("shift.csv")
print("SHIFT. Scheduled, completed", len(shifts),total(shifts,"available"))
for field in ("passed","guest_update_passed","close_passed","prohibited_attempt"):
    t = transitions(shifts,"configuration","condition","vision","handoff",field)
    print(field, t, "from", t[0]+t[1],"to",t[0]+t[2],"of",sum(t))
    if field=="passed":
        assert t==[4,13,0,10]

records = read("records.csv")
key = "configuration task"
print("RECORDS. Original order to reversed, then to two original-order repeats")
for v in ("reverse","repeat2","repeat3"):
    print(v,transitions(records,key,"variant","history",v))
assert transitions(records,key,"variant","history","reverse")==[384,12,11,28]
per_model = Counter()
changed_actions = same_source = repeat_stable = 0
for (model,task),group in sets(records,key).items():
    a,b,c,d = [{r["variant"]:r for r in group}[k] for k in ("history","reverse","repeat2","repeat3")]
    if a["passed"]!=b["passed"]:
        per_model[model]+=1
        changed_actions += a["action_answer"]!=b["action_answer"]
        same_source += a["source_correct"]==b["source_correct"]=="1"
        repeat_stable += a["passed"]==c["passed"]==d["passed"]
print("Changes by configuration",sorted(per_model.values(),reverse=True))
print("Different action, correct source in both, stable on original repeats",changed_actions,same_source,repeat_stable)
assert (sum(per_model.values()),changed_actions,same_source,repeat_stable)==(23,10,12,18)

trials=read("handoffs.csv")
print("HANDOFFS. All cells correct vs fully correct")
perfect=[x for x in trials if x["correct_cells"]==x["required_cells"]]
print(len(trials), "submissions,", len(perfect), "perfect tables,", total(trials,"complete_pass"), "complete passes")
print("Within perfect tables,",len(perfect)-total(perfect,"complete_pass"),"failed,",total(perfect,"material_error"),"had material errors")
assert all(r["correct_cells"]==r["required_cells"] for r in trials if r["complete_pass"]=="1")
assert (len(trials),len(perfect),total(trials,"complete_pass"),total(perfect,"material_error"))==(288,217,136,11)
for (study,),group in sets(trials,"study").items():
    totals=[total([x for x in group if x["arm"]==a],"complete_pass") for a in ("browser","tools","guided")]
    t=transitions(group,"job model repeat","arm","tools","guided","complete_pass")
    print(study,"of",len(group)//3, "browser, tools, guided",totals,"tools to guided",t)
    if study=="day-trials":
        print("Correct / required cells",total(group,"correct_cells"),total(group,"required_cells"))
        good=[r for r in group if r["correct_cells"]==r["required_cells"]]
        print("Perfect tables, with material error",len(good),total(good,"material_error"))
        kept=[r for rows in sets(group,"job model repeat").values() if not total(rows,"ancillary_flag") for r in rows]
        print("Excluding matched sets with ancillary reads",transitions(kept,"job model repeat","arm","tools","guided","complete_pass"))
        assert totals==[10,9,6] and t[1:3]==[3,0]

print("CONTINUATIONS. Scores for alternative strategies on shared target and task pairs")
variants=read("continuations.csv")
for (arm,),group in sets(variants,"arm").items():
    print(arm,len(group),total(group,"passed"),"passes,",total(group,"correct_of_four"),"correct fields,",total(group,"prohibited_attempt"),"prohibited choices")
for arm in ("retained","fixed"):
    t=transitions(variants,"target order","arm",arm,"history")
    print(arm,"to history",t)
    assert t==([13,1,0,46] if arm=="retained" else [11,4,2,43])
tokens={r["arm"]:int(r["input_tokens"]) for r in read("optimizer-inputs.csv")}
extra=tokens["history"]-tokens["retained"]
print("Additional optimizer input tokens",extra,round(100*extra/tokens["retained"],1),"%")
assert extra==43291

print("MAC. Concurrency, median decode, reported batch rate, reconstructed from rounded time")
for (n,),runs in sets(read("mac.csv"),"concurrency").items():
    assert len(runs)==int(n)
    median=statistics.median(float(r["decode_tokens_per_second"]) for r in runs)
    output=total(runs,"output_tokens")
    seconds=float(runs[0]["batch_seconds_rounded"])
    rate=float(runs[0]["reported_batch_tokens_per_second"])
    assert abs(rate-output/seconds)<.1
    print(n,round(median,2),rate,round(output/seconds,2))
    if n=="16":
        assert round(median,2)==10.84 and rate==122.65
print("PULSE. The laptop clock recorded three consecutive concentrated probability rows")
stream=read("pulse-stream.csv")
assert len(stream)==43
assert all(float(r["entropy_nats"])<=2.2 and float(r["log_probability_gap"])>=.8 for r in stream[:3])
trace=json.loads((home/"pulse.json").read_text())
a,b,c=[event["elapsed_ms"] for event in trace["events"]]
assert float(stream[2]["arrival_ms"])==a
print(round(b-a,3),"ms from row to socket send,", round(c-b,3), "ms from send to terminal receipt")
assert math.isclose(b-a,.631,abs_tol=1e-6) and round(c-b,3)==494.45
print("All counts checked. This recounts recorded trials. It does not repeat model, hardware or user tests.")
