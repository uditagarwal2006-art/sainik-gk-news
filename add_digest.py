#!/usr/bin/env python3
"""Check one day's digest and add it to news.json (newest 45 days kept).

Usage: python3 add_digest.py digest.json
Stops with an error, changing nothing, if the digest is not valid.
"""
import datetime, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.join(HERE, "news.json")


def fail(msg):
    sys.exit("NOT ADDED: " + msg)


def text(v, name, limit=600):
    if not isinstance(v, str) or not v.strip():
        fail(name + " is missing")
    if len(v) > limit:
        fail(f"{name} is longer than {limit} characters")
    if re.search(r"[<>\r\n]|https?://", v):
        fail(name + " has a link, a line break or < >")
    return v.strip()


def clean(d):
    if not isinstance(d, dict):
        fail("the digest is not a JSON object")
    date = text(d.get("date"), "date", 10)
    try:
        datetime.date.fromisoformat(date)
    except ValueError:
        fail("the date must look like 2026-12-25")
    out = {"date": date, "topic": text(d.get("topic"), "topic", 100), "news": [], "facts": [], "quiz": []}
    for i, n in enumerate(d.get("news") or []):
        out["news"].append({k: text(n.get(k), f"news {i+1} {k}") for k in ("text", "date", "remember")})
    for i, f in enumerate(d.get("facts") or []):
        out["facts"].append(text(f, f"fact {i+1}"))
    out["fact"] = text(d.get("fact"), "fact")
    w = d.get("word") or {}
    out["word"] = {k: text(w.get(k), "word " + k) for k in ("word", "meaning", "example")}
    for i, q in enumerate(d.get("quiz") or []):
        n = f"question {i+1}"
        o = q.get("options")
        if not isinstance(o, list) or len(o) != 4:
            fail(n + " must have 4 options")
        o = [text(x, n + " option", 200) for x in o]
        if len({x.lower() for x in o}) != 4:
            fail(n + " has two options that are the same")
        a = q.get("answer")
        if type(a) is not int or not 0 <= a <= 3:
            fail(n + " answer must be 0, 1, 2 or 3")
        out["quiz"].append({"q": text(q.get("q"), n), "options": o, "answer": a, "why": text(q.get("why"), n + " why"), "topic": text(q.get("topic"), n + " topic", 100)})
    if not out["news"] or len(out["facts"]) < 5 or len(out["quiz"]) < 5:
        fail("needs at least 1 news item, 5 facts and 5 questions")
    if not any(q["topic"] == "Current affairs" for q in out["quiz"]):
        fail("no question has the topic Current affairs")
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        with open(sys.argv[1], encoding="utf-8") as f:
            new = clean(json.load(f))
    except (OSError, ValueError) as e:
        fail(f"cannot read the digest: {e}")
    with open(NEWS, encoding="utf-8") as f:
        days = {d["date"]: d for d in json.load(f)}
    days[new["date"]] = new
    keep = [days[k] for k in sorted(days)][-45:]
    with open(NEWS + ".tmp", "w", encoding="utf-8") as f:
        json.dump(keep, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(NEWS + ".tmp", NEWS)
    print(f"ADDED {new['date']}: {len(new['news'])} news, {len(new['facts'])} facts, {len(new['quiz'])} questions. {len(keep)} day(s) in news.json")


if __name__ == "__main__":
    main()
