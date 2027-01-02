"""Builds plan.json: every day, topic, video, problem and note for 2 Jan to 15 Feb 2027.

Content lives in content/: dsa.py (NeetCode roadmap order), swe.py, ai.py, fde.py, ship.py (AI projects) and tips.py.

Each day has a fixed key: its date in the first version of the plan, with a "b" for the second half of a day that was split.
Days run in key order from START. Notes and wrap-up ticks are saved by key, so the plan can move without losing them.
"""
import datetime as dt
import json
import os
import re
import sys

from content import ai, dsa, fde, ship, swe
from content.dsa_videos import VIDEOS
from content.tips import TIPS

HERE = os.path.dirname(os.path.abspath(__file__))
START, END = dt.date(2027, 1, 2), dt.date(2027, 2, 15)
MODULES = {"swe": swe, "ai": ai, "fde": fde, "ship": ship}

# First part, days that aren't DSA: (key, subject, slot, DSA topics to review first, or a video to start early, or nothing)
OTHER = [("2026-12-30", "swe", "P1-1", ["arrays"]), ("2027-01-02", "ai", "P1-1", ["two-pointers", "stack"]),
         ("2027-01-03", "fde", "P1-1", ["two-pointers", "stack"]), ("2027-01-05", "swe", "P1-2", ["sliding-window", "binary-search"]),
         ("2027-01-07", "ai", "P1-2", ["linked-list"]), ("2027-01-09", "fde", "P1-2", ["trees"]),
         ("2027-01-11", "ai", "P1-3", ["heap", "tries"]), ("2027-01-11b", "ai", "P1-4", None),
         ("2027-01-13", "swe", "P1-3", "graphs-1"), ("2027-01-13b", "swe", "P1-4", None)]
# Second part: the subject that follows each DSA session
ROTATE = {"2027-01-14": ("swe", "P2-1"), "2027-01-15": ("ai", "P2-1"), "2027-01-16": ("fde", "P2-1"), "2027-01-18": ("swe", "P2-2"),
          "2027-01-19": ("ai", "P2-2"), "2027-01-20": ("fde", "P2-2"), "2027-01-21": ("swe", "P2-3"), "2027-01-22": ("ai", "P2-3"),
          "2027-01-23": ("fde", "P2-3"), "2027-01-25": ("swe", "P2-4"), "2027-01-26": ("ai", "P2-4"), "2027-01-27": ("fde", "P2-4"),
          "2027-01-28": ("swe", "P2-5"), "2027-01-29": ("ai", "P2-5"), "2027-01-30": ("fde", "P2-5")}
MOCKS = {"2027-01-17": ("Mock: software engineer", ["Two coding problems, 45 minutes, thinking out loud", "One system design, 45 minutes",
                        "Behavioral questions, 30 minutes", "Write down every mistake and what you'd do next time"]),
         "2027-01-24": ("Mock: AI / ML and FDE", ["ML system design, 45 minutes", "LLM, RAG and agent questions, 30 minutes",
                        "Decomposition, 45 minutes", "SQL, 30 minutes", "Write down every mistake and what you'd do next time"]),
         "2027-01-31": ("Final mock", ["Coding, system design and behavioral, back to back", "Read through your list of mistakes", "Rest. You're ready."])}

# After the final mock: one AI project slot a day, then two spare days
SHIP = {f"2027-02-0{i}": f"P3-{i}" for i in range(1, 8)}
SPARE = {"2027-02-14": ("Catch up", ["Finish anything you haven't ticked, oldest first", "Solve 3 problems again that you needed the video for",
                        "Fix what still fails in your projects"]),
         "2027-02-15": ("Last look", ["Finish anything left from yesterday", "Read your list of mistakes from the three mocks",
                        "Say your story out loud once, in two minutes", "Open every project link in a private window"])}

ITEMS, TOPICS = {}, {}
slug = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:44].strip("-")

def item(iid, text, kind, track, topic=None, links=(), tag="", opt=False):
    assert iid not in ITEMS, "duplicate item " + iid
    ITEMS[iid] = {"t": text, "k": kind, "tr": track, "links": list(links)}
    if tag: ITEMS[iid]["tag"] = tag
    if opt: ITEMS[iid]["opt"] = 1
    if topic: TOPICS[topic]["items"].append(iid)
    return iid

def add_topics(track, rows):
    for t in rows:
        TOPICS[t["id"]] = {"track": track, "name": t["name"], "label": t["label"], "needs": t["needs"], "pos": list(t["pos"]),
                           "what": t["what"], "spot": t["spot"], "code": t.get("code", ""), "remember": t["remember"],
                           "watch": t.get("watch", []), "say": t.get("say", ""), "fact": t.get("fact", ""), "items": [], "days": []}

def problem(s, opt):
    o = NC[s]
    url = f"https://neetcode.io/problems/{o['nc']}" if o["premium"] else f"https://leetcode.com/problems/{s}/"
    links = [{"k": "nc" if o["premium"] else "lc", "u": url, "n": o["problem"]},
             {"k": "sol", "u": "https://www.youtube.com/watch?v=" + o["video"], "n": o["problem"], "c": "NeetCode"}]
    return item(s, o["problem"], "solve", "dsa", BY_PATTERN[o["pattern"]], links, o["difficulty"], opt)

def dsa_blocks(steps, one=False):
    """Turns (kind, topic, minutes, items) steps into blocks. `one` means the day has a single topic, so skip its name."""
    out = []
    for kind, topic, minutes, what in steps:
        if kind == "learn":
            ids = [item(f"{topic}-{key}", text, "learn", "dsa", topic, VIDEOS[key]) for text, key in dsa.LEARN[what]]
            out.append({"title": "Learn", "sub": "" if one else TOPICS[topic]["name"], "minutes": minutes, "kind": kind, "track": "dsa", "items": ids})
        elif kind == "solve":
            ids = [problem(s, False) for s in what]
            out.append({"title": "Solve", "sub": f"{len(ids)} problems" if one else TOPICS[topic]["name"], "minutes": minutes, "kind": kind, "track": "dsa", "items": ids})
        else:
            out.append({"title": "Stretch", "sub": "Harder ones, only if you have time", "minutes": 0, "kind": "solve", "opt": 1, "track": "dsa",
                        "items": [problem(s, True) for s in what]})
    return out

def plain(key, name, title, minutes, texts, track="dsa", kind="review", sub=""):
    ids = [item(f"{name}-{key[5:]}-{i + 1}", t, kind, track) for i, t in enumerate(texts)]
    return {"title": title, "sub": sub, "minutes": minutes, "kind": kind, "track": track, "items": ids}

def topic_blocks(track, slot):
    out = []
    for t in (t for t in MODULES[track].TOPICS if t["slot"] == slot):
        ids = [item(f"{t['id']}-{slug(text)}", text, kind, track, t["id"], links) for kind, text, links in t["items"]]
        out.append({"title": t["name"], "sub": "", "minutes": t["minutes"], "kind": "do", "track": track, "items": ids, "topic": t["id"]})
    return out

NC = {o["slug"]: o for o in json.load(open(os.path.join(HERE, "data", "neetcode150.json"), encoding="utf-8"))}
BY_PATTERN = {t["pattern"]: t["id"] for t in dsa.TOPICS}

def build():
    add_topics("dsa", dsa.TOPICS)
    for k, m in MODULES.items(): add_topics(k, m.TOPICS)
    dsa_days, sessions = {d[0]: d for d in dsa.DAYS}, {d[0]: d for d in dsa.SESSIONS}
    other = {d[0]: d for d in OTHER}
    keys, days = sorted([*dsa_days, *sessions, *other, *MOCKS, *SHIP, *SPARE]), []
    assert START + dt.timedelta(days=len(keys) - 1) == END, "the days don't fill START to END"
    for i, key in enumerate(keys):
        date = START + dt.timedelta(days=i)
        if key in dsa_days:
            _, theme, steps = dsa_days[key]; one = len({s[1] for s in steps if s[1]}) == 1
            blocks = dsa_blocks(steps, one)
            wrap = plain(key, "wrap", "Wrap up", 15, ["Write each problem's pattern and Big-O in one line", "List the ones you needed the video for. You'll solve them again next time."])
            stretch = [b for b in blocks if b.get("opt")]
            blocks = [b for b in blocks if not b.get("opt")] + [wrap] + stretch
            focus, dots = "dsa", ["dsa"]
        elif key in other:
            _, focus, slot, after = other[key]
            if after is None:
                warm = []
            elif isinstance(after, str):
                warm = dsa_blocks([("learn", "graphs", 60, after)])
            else:
                names = " or ".join(TOPICS[a]["name"] for a in after)
                warm = [plain(key, "warm", "Warm up", 60, [f"Solve 2 problems again without help, from {names}", "Finish anything left from your last DSA day"], sub="No new topic")]
            blocks, theme, dots = warm + topic_blocks(focus, slot), MODULES[focus].THEMES[slot], [focus]
        elif key in MOCKS:
            theme, texts = MOCKS[key]; focus, dots = "mock", ["mock"]
            blocks = [plain(key, "mock", "Do it like the real thing", 180, texts, "mock", "mock")]
        elif key in sessions:
            _, short, _, steps = sessions[key]; focus, slot = ROTATE[key]
            rest = topic_blocks(focus, slot); mine = dsa_blocks(steps); extra = [b for b in mine if b.get("opt")]
            blocks = [b for b in mine if not b.get("opt")] + rest + extra
            theme, dots = f"{short} + {MODULES[focus].THEMES[slot]}", ["dsa", focus]
        elif key in SHIP:
            focus, dots, slot = "ship", ["ship"], SHIP[key]
            blocks, theme = topic_blocks(focus, slot), ship.THEMES[slot]
        else:
            theme, texts = SPARE[key]; focus, dots = "review", ["review"]
            blocks = [plain(key, "spare", "In this order", 180, texts, "review", "review")]
        topics = []
        for b in blocks:
            for x in b["items"]:
                t = next((t for t, v in TOPICS.items() if x in v["items"]), None)
                if t and not b.get("opt"):
                    if t not in topics: topics.append(t)
                    if i not in TOPICS[t]["days"]: TOPICS[t]["days"].append(i)
        if key not in sessions: topics.sort(key=lambda t: TOPICS[t]["track"] != focus)
        days.append({"key": key, "date": date.isoformat(), "label": f"{date:%a} {date.day} {date:%b}", "long": f"{date:%A} {date.day} {date:%B}", "focus": focus,
                     "dots": dots, "theme": theme, "minutes": sum(b["minutes"] for b in blocks), "topics": topics, "blocks": blocks})

    placed = [x for x in ITEMS if x in NC]
    assert len(placed) == len(NC) == 150, "every NeetCode 150 problem must appear once"
    for t, v in TOPICS.items():
        assert v["items"] and v["days"], "topic never scheduled: " + t
        order = {"learn": 0, "solve": 1, "do": 1}
        if v["track"] == "dsa": v["items"].sort(key=lambda x: (order[ITEMS[x]["k"]], ITEMS[x].get("opt", 0)))
        for n in v["needs"]:
            assert min(TOPICS[n]["days"]) <= min(v["days"]), f"{t} is scheduled before {n}, which it needs"
    order = {k: [t for t, v in TOPICS.items() if v["track"] == k] for k in ("dsa", *MODULES)}
    study = sorted(TOPICS, key=lambda t: (min(TOPICS[t]["days"]), days[min(TOPICS[t]["days"])]["topics"].index(t)))
    return {"start": START.isoformat(), "end": END.isoformat(),
            "tracks": {"dsa": "DSA", "swe": "SWE", "ai": "AI / ML", "fde": "FDE & SQL", "ship": "AI projects"},
            "short": {"dsa": "DSA", "swe": "SWE", "ai": "AI/ML", "fde": "FDE", "ship": "Build", "mock": "Mock", "review": "Spare"},
            "focus": {"dsa": "DSA day", "swe": "SWE and system design day", "ai": "AI / ML day", "fde": "FDE, SQL and behavioral day",
                      "ship": "AI projects day", "mock": "Mock interview day", "review": "Spare day"},
            "source": {k: m.SOURCE for k, m in MODULES.items()},
            "order": order, "study": study, "topics": TOPICS, "items": ITEMS, "days": days, "tips": TIPS, "method": dsa.METHOD,
            "count": {k: [x for t in ids for x in TOPICS[t]["items"] if not ITEMS[x].get("opt")] for k, ids in order.items()},
            "old": json.load(open(os.path.join(HERE, "data", "old_ids.json"), encoding="utf-8"))}

if __name__ == "__main__":
    plan = build()
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=1)
    hrs = sum(d["minutes"] for d in plan["days"]) / 60
    vids = {l["u"] for i in plan["items"].values() for l in i["links"] if l["k"] == "watch"}
    print(f"{len(plan['days'])} days, {hrs:.1f} h, {len(plan['items'])} items, {len(plan['topics'])} topics, {len(vids)} teaching videos, 150 problems with solutions")
