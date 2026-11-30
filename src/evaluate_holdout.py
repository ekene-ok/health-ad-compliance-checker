"""Run the rules once on 24 ads written after the rules were finished, to get an honest catch rate.
Writes results/holdout.csv and results/holdout_summary.csv. Do not tune the rules against these ads."""
from pathlib import Path
import json
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adcheck import check


def main():
    rows = []
    for a in json.loads((ROOT / "data" / "holdout_ads.json").read_text()):
        cats = sorted({x["category"] for x in check(a)})
        exp = a["expected"]
        rows.append(dict(id=a["id"], text=a["primary"], expected=exp or "Compliant", flagged=", ".join(cats),
                         correct=(exp in cats) if exp else not cats, any_flag=bool(cats)))
    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "holdout.csv", index=False)
    bad, ok = df[df.expected != "Compliant"], df[df.expected == "Compliant"]
    s = pd.DataFrame([{"breaks": len(bad), "caught": int(bad.correct.sum()), "flagged_any": int(bad.any_flag.sum()), "compliant": len(ok),
                       "false_alarms": int((~ok.correct).sum())}])
    s.to_csv(ROOT / "results" / "holdout_summary.csv", index=False)
    print(s.to_string(index=False)); print(df[~df.correct].to_string(index=False))


if __name__ == "__main__":
    main()
