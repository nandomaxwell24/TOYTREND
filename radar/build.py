"""python3 -m radar.build [--refresh]: recount news if asked, score, log calls, write dist/index.html."""
import datetime as dt, json, os, sys
from data.brands import B
from radar import news, score

RESEARCHED = dt.date(2026, 12, 27)


def embed(o):
    return json.dumps(o, ensure_ascii=False).replace("<", "\\u003c")


def main():
    day = dt.date.fromisoformat(open("data/counted.txt").read().strip())
    counts = json.load(open("data/news.json"))
    if "--refresh" in sys.argv:
        day = dt.date.today()
        new = news.collect(json.load(open("data/queries.json")), day)
        stale = [k for k, v in new.items() if None in v]
        print("kept old counts for:", stale or "none")
        if len(stale) > len(new) // 2:
            sys.exit("Most news requests failed; nothing was changed.")
        # a failed source keeps the last good series
        counts.update({k: v for k, v in new.items() if None not in v})
        json.dump(counts, open("data/news.json", "w"))
        open("data/counted.txt", "w").write(day.isoformat())
    rows = score.rank([score.score(b, counts[b["id"]]) for b in B])
    path, week = "data/calls.jsonl", day.strftime("%G-W%V")
    old = open(path).read() if os.path.exists(path) else ""
    seen = {(d["week"], d["id"]) for d in map(json.loads, old.splitlines())}
    with open(path, "a") as f:
        for r in rows:  # first call of the week is kept; brands added later are logged too
            if (week, r["id"]) not in seen:
                f.write(json.dumps({"week": week, "id": r["id"], "stage": r["stage"], "actions": r["actions"], "news": r["news"][-1]}) + "\n")
    data = {"brands": rows, "order": score.ORDER, "backtest": json.load(open("data/backtest_2024.json")),
            "updated": f"{day.day} {day:%B %Y}", "researched": f"{RESEARCHED.day} {RESEARCHED:%B %Y}", "market": json.load(open("data/market.json")), "reviews": ["27 March 2027", "27 June 2027", "27 December 2027"]}
    os.makedirs("dist", exist_ok=True)
    open("dist/index.html", "w").write(open("radar/template.html").read().replace("/*DATA*/", embed(data)))
    print(len(rows), "brands;", week)


if __name__ == "__main__":
    main()
