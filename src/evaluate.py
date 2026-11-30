"""How well the rules do on the labelled test set. Writes results/evaluation.csv and results/by_category.csv."""
from pathlib import Path
import json
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adcheck import check, verdict


def main():
    ads = json.loads((ROOT / "data" / "test_ads.json").read_text())
    rows = []
    for a in ads:
        f = check(a)
        cats = sorted({x["category"] for x in f})
        rows.append(dict(id=a["id"], brand=a["brand"], expected=a["expected"] or "Compliant", hard=a["hard"],
                         verdict=verdict(f), flagged=", ".join(cats),
                         caught=(a["expected"] in cats) if a["expected"] else None,
                         false_alarm=bool(f) if a["expected"] is None else None))
    df = pd.DataFrame(rows)
    (ROOT / "results").mkdir(exist_ok=True)
    df.to_csv(ROOT / "results" / "evaluation.csv", index=False)
    bad = df[df.expected != "Compliant"]
    by = bad.groupby(["expected", "hard"]).agg(ads=("id", "size"), caught=("caught", "sum")).reset_index()
    by["catch_rate"] = (by.caught / by.ads).round(3)
    by.to_csv(ROOT / "results" / "by_category.csv", index=False)
    comp = df[df.expected == "Compliant"]
    summary = pd.DataFrame([{
        "compliant_ads": len(comp), "false_alarms": int(comp.false_alarm.sum()),
        "clear_breaks": int((~bad.hard).sum()), "clear_caught": int(bad[~bad.hard].caught.sum()),
        "hidden_breaks": int(bad.hard.sum()), "hidden_caught": int(bad[bad.hard].caught.sum()),
    }])
    summary.to_csv(ROOT / "results" / "summary.csv", index=False)
    print(summary.to_string(index=False)); print(by.to_string(index=False))
    print(df[(df.caught == False) & (~df.hard)].to_string(index=False))


if __name__ == "__main__":
    main()
