"""Rebuild the teaching example and check the published fleet totals. Python 3.8+."""
from itertools import product
import json
from pathlib import Path

ROWS = ((1, 2, 3), (4, 5), (6,))


def classify(released=(), busy=()):
    """Messages are numbered 1..6. Chats are A, B and C. No work is started."""
    state = {}
    for name, messages in zip("ABC", ROWS):
        available = name not in busy
        for message in messages:
            if message not in released:
                state[message] = "held"
            elif available:
                state[message] = "ready"
                available = False
            else:
                state[message] = "queued"
    return state


def check_fixture():
    checked = 0
    for switches in product((False, True), repeat=9):
        released = {i for i in range(1, 7) if switches[i - 1]}
        busy = {name for name, flag in zip("ABC", switches[6:]) if flag}
        # Independent check. Intersect each idle chat with the released set,
        # then take the earliest member of each nonempty intersection.
        candidates = [released.intersection(row) for chat, row in zip("ABC", ROWS)
                      if chat not in busy]
        expected = {min(group) for group in candidates if group}
        actual = classify(released, busy)
        assert {i for i, s in actual.items() if s == "ready"} == expected
        assert {i for i, s in actual.items() if s == "queued"} == released - expected
        assert {i for i, s in actual.items() if s == "held"} == set(range(1, 7)) - released
        checked += 1
    assert checked == 512
    return checked


def check_totals(data):
    states = data["at_recheck"]
    assert sum(s["requests"] for s in states.values()) == data["requests"] == 16093
    assert sum(s["with_recorded_model_turn"] for s in states.values()) == 15922
    assert data["with_recorded_model_turn"] == 15922
    assert states["held"] == {"requests": 6, "with_recorded_model_turn": 0}
    assert data["held_per_chat"] == list(map(len, ROWS))
    assert len(data["comparisons"]) == 2
    for read in data["comparisons"]:
        assert read["unstarted"] == sum(data["held_per_chat"])
        assert read["one_per_idle_chat"] == len(ROWS)
        assert read["ready"] == list(classify().values()).count("ready") == 0
        assert read["held"] == list(classify().values()).count("held") == 6
    assert len(data["after_change"]) == 3
    assert all((row["ready"], row["held"]) == (0, 6) for row in data["after_change"])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so Python evaluates the assertions.")
    data = json.loads(Path(__file__).with_name("observations.json").read_text(encoding="utf-8"))
    check_totals(data)
    print("Aggregate checks passed. {:,} requests, {:,} chats, {} Macs.".format(
        data["requests"], data["chats"], data["machines"]))
    print("Two comparisons and three later readings agree with the held example.")
    print("\n{:<29}  ready   queued   held".format("Teaching example"))
    for label, released, busy in [
        ("Original holds", (), ""),
        ("Release 02", (2,), ""),
        ("Release 01 and 02", (1, 2), ""),
        ("Release all", range(1, 7), ""),
        ("Release all, A busy", range(1, 7), "A"),
    ]:
        result = list(classify(released, busy).values())
        print("{:<29}  {:>5}   {:>6}   {:>4}".format(
            label, *(result.count(s) for s in ("ready", "queued", "held"))))
    print("\nAll {} hold and busy combinations passed.".format(check_fixture()))
