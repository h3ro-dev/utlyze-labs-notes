"""Recount the published rows with Python 3.10+. Optional --trees checks three local public snapshots."""
import argparse, csv, hashlib, json, random, statistics, subprocess
from collections import Counter, defaultdict
from pathlib import Path
from math import isclose

base = Path(__file__).resolve().parent
def read(name):
    with (base / (name + ".csv")).open(newline="") as data:
        return list(csv.DictReader(data))

def total(rows, name):
    return sum(int(row[name]) for row in rows)

def digest(paths):
    return hashlib.sha256("".join(s + "\n" for s in sorted(paths)).encode()).hexdigest()

def setup():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--trees", type=Path, help="Directory containing the three checkouts in snapshots.json")
    return args.parse_args()

def synthetic():
    from search_study import SEED, COUNTS, NQ, N, phrase
    rng = random.Random(SEED)
    by_term = {}
    for number, count in enumerate(n for n in COUNTS for _ in range(NQ)):
        paths = [f"{i//128:02d}/{i:04d}.txt" for i in rng.sample(range(N), count)]
        by_term[phrase(number)] = count, digest(paths)
    return by_term

def public(trees, queries):
    from source_search import extensions
    ref = json.loads((base / "snapshots.json").read_text())["public_repositories"]
    paths = {q: [] for q in queries}
    partial = Counter()
    parts = {q: [q[i:i+3].encode() for i in range(len(q)-2)] for q in queries}
    for repo, info in ref.items():
        project = repo.split("/")[1]
        folder = trees / project
        def git(*args):
            return subprocess.check_output(["git", "-C", str(folder), *args])
        assert git("rev-parse", "HEAD").decode().strip() == info["sha"], repo
        fingerprint = hashlib.sha256()
        size = count = 0
        for b in sorted(git("ls-files", "-z").split(b"\0")):
            if not b:
                continue
            path = folder / b.decode()
            if path.suffix[1:].lower() not in extensions or path.is_symlink() or not path.is_file():
                continue
            if not 0 < path.stat().st_size <= 1048576:
                continue
            data = path.read_bytes()
            if b"\0" in data:
                continue
            count += 1
            size += len(data)
            fingerprint.update(b + b"\0" + hashlib.sha256(data).hexdigest().encode() + b"\n")
            text = data.lower()
            pieces = [text[i:i+65792] for i in range(0,len(text),65536) if i == 0 or len(text)-i > 256]
            for q in queries:
                if any(all(part in piece for part in parts[q]) for piece in pieces):
                    partial[q] += 1
                if q.encode() in text:
                    paths[q].append(project + "/" + b.decode())
        assert (count, size, fingerprint.hexdigest()) == (info["files"], info["bytes"], info["hash"]), repo
    for row in read("candidates"):
        assert partial[row["term"]] == int(row["all_trigrams_in_piece"]) == int(row["files_considered"])
    print("Rebuilt candidate counts for all 24 terms from the three public snapshots.")
    return {q: (len(p), digest(p)) for q, p in paths.items()}

def search(trees):
    rows = read("searches")
    machines = read("machines")
    assert len(machines) == 6 and len(rows) == 792
    assert len({(r["corpus"], r["mac"], r["term"], r["round"]) for r in rows}) == len(rows)
    expected = {"generated": synthetic(), "source": {}}
    if trees:
        expected["source"] = public(trees, {r["term"] for r in rows if r["corpus"] == "source"})
    answers = defaultdict(set)
    for r in rows:
        n = int(r["matches"])
        assert int(r["scan_files"]) == int(r["index_files"]) == n and r["same_file_set"] == "1"
        assert float(r["index_ms"]) > 0 and float(r["scan_ms"]) > 0
        key = r["corpus"], r["term"]
        answer = n, r["file_set_sha256"]
        answers[key].add(answer)
        if expected[key[0]]:
            assert answer == expected[key[0]][key[1]], key
    assert len(answers) == 66 and all(len(s) == 1 for s in answers.values())
    candidates = {row["term"]: row for row in read("candidates")}
    assert len(candidates) == 24
    for q, row in candidates.items():
        assert int(row["files_matching"]) == next(iter(answers["source",q]))[0]
        assert int(row["files_considered"]) == int(row["files_matching"]) + int(row["candidates_without_match"])
    for q, pair in [("queue",(228,227)),("agent",(620,255))]:
        assert (int(candidates[q]["files_considered"]),int(candidates[q]["files_matching"])) == pair
    print("Candidates to matches, queue 228 to 227, agent 620 to 255.")
    wins = Counter()
    print("Corpus     Mac       Pairs   Faster with index    Median scan / index   Total ms saved incl. setup")
    for m in machines:
        k = m["corpus"]
        subset = [r for r in rows if (r["mac"], r["corpus"]) == (m["mac"], k)]
        assert len(subset) == (96 if k == "source" else 168)
        assert sorted(int(r["run_order"]) for r in subset) == list(range(1, len(subset)+1))
        assert set(Counter((r["term"], r["first"]) for r in subset).values()) == {2}
        a, b = ([float(r[arm + "_ms"]) for r in subset] for arm in ("scan", "index"))
        w = sum(x > y for x, y in zip(a, b))
        wins[k] += w
        saving = sum(a) - sum(b) - float(m["walk_ms"]) - float(m["build_ms"])
        print(f'{k:10} {m["mac"]:9} {len(subset):4} {w:15}       {statistics.median(a):8.2f} / {statistics.median(b):6.2f} ms    {saving:10.1f}')
    assert wins == {"source": 265, "generated": 415}
    for n in (1, 8192):
        sample = [r for r in rows if r["corpus"] == "generated" and int(r["matches"]) == n]
        assert len(sample) == 72
        count = sum(float(r["scan_ms"]) > float(r["index_ms"]) for r in sample)
        assert count == (72 if n == 1 else 2)
        print(f"Generated set, {n} matches: index faster in {count}/72.")
    print("Matched file sets in all 792 recorded pairs. Rebuilt generated target sets" +
          (" and independently verified all three source trees." if trees else ". Supply --trees to rebuild source target sets."))

def field():
    tests = read("callbacks")
    assert len(tests) == 32 and len(set(r["response"] for r in tests)) == 4
    assert len({(r["response"], r["rejections"]) for r in tests}) == 32
    for r in tests:
        n = int(r["rejections"])
        assert n in range(8) and int(r["old_attempts"]) == 1 and int(r["new_attempts"]) == min(7, n+1)
        assert int(r["old_confirmed"]) == (n == 0) and int(r["new_confirmed"]) == (n < 7)
        assert r["identical_payload"] == r["observed_per_version"] == "1"
    print("Confirmed callbacks", total(tests, "old_confirmed"), "to", total(tests, "new_confirmed"), "of", len(tests))
    receipts = read("inbox")
    assert len(receipts) == 9 and all(r["messages"] == r["deliveries"] == "32" for r in receipts)
    for op in ("send", "ack", "poll"):
        sample = [(int(r["receipts"]), int(r["json_bytes"])) for r in receipts if r["operation"] == op]
        assert len(sample) == 3
        if op == "poll":
            assert sample == [(24, 994824), (0, 0), (0, 0)]
        else:
            assert len(set(sample)) == 1 and sample[0][0] == 32
    print("24 expired polls cleared. 64 write receipts remained through retries.")
    memory = read("memory")
    assert len(memory) == 84
    scores = [sum(r["useful"] == r[a] for r in memory) for a in ("word_match", "judge")]
    assert scores == [60, 79] and total(memory, "useful") == 40 and total(memory,"judge") == 35
    assert all(x["useful"] == "1" for x in memory if x["judge"] == "1")
    print("Correct memory choices", scores, "of 84. Five useful entries left out.")
    flags = read('decisions')
    assert len(flags) == 11 and total(flags, 'expected') == 5
    assert all(r['expected'] == r['after'] for r in flags)
    assert all(r['before']=='1' for r in flags if r['expected']=='0')
    assert sum(r['before']=='1' and r['expected']=='1' for r in flags)==3
    print("False decision flags 6 to 0. Correct flags 3 to 5.")
    media = read("endings")
    assert len(media) == 36 and Counter(x["series"] for x in media) == {"03":3,"04":33}
    for r in media:
        assert isclose(float(r["end_s"]) - float(r["start_s"]), 3.8, abs_tol=.002)
        assert float(r["old_dbfs"]) > -60 and r["new_silence"] == r["same_video"] == r["same_length"] == "1"
        assert r["frames_before"] == r["frames_after"]
    print("Quiet endings 0 to 36 of 36 with matching video streams.")
    art = read("artwork")
    assert len(art) == 31 and all(int(r["webp_bytes"]) < int(r["png_bytes"]) for r in art)
    resized = sum(any(r[k + "_before"] != r[k + "_after"] for k in ("width","height")) for r in art)
    assert resized == 16
    assert (total(art,"png_bytes"),total(art,"webp_bytes")) == (98298895,2462434)
    print("Artwork bytes",total(art,"png_bytes"),"to",total(art,"webp_bytes"),"with",resized,"resized files.")
    layout = read("layout")
    assert len(layout) == 16 and sum(int(r["overflow_before_px"]) > 0 for r in layout) == 12
    assert not any(int(r["overflow_after_px"]) for r in layout)
    print("Horizontal overflow 12 to 0 of 16 checks.")
    standby = read("standby")
    assert len(standby) == 4
    for records in [standby,[r for r in standby if r["full_tree_stable"] == "1"]]:
        timing = [sum(float(r["wall_"+k]) for r in records) for k in ("before","after")]
        print("Standby listing and sizing",len(records),"pairs",*[round(t,4) for t in timing],"s")
        assert round(100 * (1-timing[1]/timing[0]),1) == (66.0 if len(records)==4 else 66.4)
    browser = read("browser")
    assert all(r["profiles"] == "44" and r["stale_locks_cleared"] == "1" for r in browser)
    assert [int(r["process_reads"]) for r in browser] == [88,2]
    print("Browser process reads", [int(r["process_reads"]) for r in browser])
    disk = read("checkouts")
    net = (int(disk[-1]["to_bytes"]) - int(disk[0]["from_bytes"])) / 2**30
    assert round(net,3)==155.798 and total(disk,"files")==79299
    print(f"Observed free-space change {net:+.3f} GiB across two passes.")
    context = read("context")
    assert len(context)==3 and all([r["input_bytes"], r["summary_bytes"], r["fresh"]]==["306170","4135","1"] for r in context)
    print("Three readings, each 306,170 bytes to 4,135 bytes in a partial status view.")

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so checks are enabled.")
    search(setup().trees)
    field()
