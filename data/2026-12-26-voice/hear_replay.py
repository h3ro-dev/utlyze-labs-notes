"""Recount the synthetic voice interruption trials from rendered PCM samples. Python 3.9+."""
import csv, hashlib, itertools, math, statistics, struct, wave
from pathlib import Path

folder = Path(__file__).resolve().parent
versions = ("earlier", "revised", "december")
freq = (330, 440, 550, 660, 770, 880, 990)
rate = 24000

def sound(hz, n):
    # The recording consists entirely of 16-bit sine waves and silence.
    return struct.pack("<" + str(n) + "h", *(round(6600 * math.sin(
        2 * math.pi * i * hz / rate)) for i in range(n)))

def read(record):
    with wave.open(str(folder / record["file"]), "rb") as source:
        assert source.getnchannels() == 1 and source.getsampwidth() == 2
        assert source.getframerate() == rate
        raw = source.readframes(source.getnframes())
    assert hashlib.sha256(raw).hexdigest() == record["pcm_sha256"]
    # Match exactly the complete expected pattern, verifying byte alignment on the way.
    # The interrupted 550 Hz packet can end at any audio block. Look for its first 32 ms.
    tones = {}
    known = bytearray(len(raw))
    for hz, ms in zip(freq, (80, 80, 32, 140, 140, 210, 100)):
        length = ms * 24
        key = sound(hz, length)
        p = raw.find(key)
        if p < 0:
            assert hz in (660, 770)
            continue
        assert not p % 2
        if hz == 550:
            # Match the cut-off wave up to the last non-zero sample.
            cap = min(len(raw) - p, 2 * rate)
            prefix = sound(hz, cap // 2)
            cut = next((j for j in range(0, cap, 2) if raw[p+j:p+j+2] != prefix[j:j+2]), cap)
            key = prefix[:cut]
            assert len(key) >= length * 2 and len(key) < 2 * rate
        known[p:p+len(key)] = key
        tones[hz] = p // 2
    # A second occurrence, a fragment, unrelated audio or a missing valid tone fails here.
    assert bytes(known) == raw
    assert tones[330] < tones[440] < tones[550] < int(record["cut_sample"])
    assert int(record["new_start_sample"]) <= tones[880] < tones[990]
    for hz in [660, 770]:
        if hz not in tones:
            continue
        if record["case"] == "during_pause":
            assert int(record["late_sample"]) <= tones[hz] < tones[880]
        else:
            assert tones[880] < tones[hz] < tones[990]
    gap = round((tones[440] - tones[330] - 80 * 24) / 24, 1)
    assert gap == float(record["gap_ms"])
    assert [int(record[k]) for k in ("tagged_replayed", "untagged_replayed", "next_complete")] == [
        int(660 in tones), int(770 in tones), int(880 in tones and 990 in tones)]
    return tones, gap

def main():
    rows = list(csv.DictReader((folder / "runs.csv").open(encoding="utf-8")))
    assert len(rows) == len({r["file"] for r in rows}) == 72
    groups = [(r, *read(r)) for r in rows]
    tested = set(itertools.permutations(versions))
    for first in (1, 7, 13, 19):
        cases = []
        for n in range(first, first+6):
            by_order = sorted([r for r in rows if int(r["block"]) == n], key=lambda x:int(x["order"]))
            assert [int(r["order"]) for r in by_order] == [1, 2, 3]
            assert {r["case"] for r in by_order} == ({"during_pause"} if first != 19 else {"during_next"})
            if n <= 18:
                assert {int(r["requested_delay_ms"]) for r in by_order} == {45 * (1 + (n-1)//6)}
            cases.append(tuple(r["version"] for r in by_order))
        assert set(cases) == tested
    print("72 WAVs verified. Each six-block set covers the six possible version orders.")
    for k in ["during_pause", "during_next"]:
        print(k)
        for version in versions:
            tests = [(t,g) for r,t,g in groups if r["case"] == k and r["version"] == version]
            n = len(tests)
            counts = [sum(h in t for t,g in tests) for h in (660,770,880,990)]
            any_old = sum(660 in t or 770 in t for t,g in tests)
            print(" ", version, "| old audio", str(any_old)+"/"+str(n), "| tagged, untagged, new, continuation", counts)
            if k == "during_pause":
                gap = [g for t,g in tests]
                print("   gap in ms between two 80 ms packets | min, median, max", min(gap), statistics.median(gap), max(gap))

if __name__ == "__main__":
    main()
