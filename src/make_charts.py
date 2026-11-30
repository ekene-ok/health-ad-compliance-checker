"""Chart for the README, from results/."""
from pathlib import Path
import sys
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brand_style as b

ROOT = Path(__file__).resolve().parents[1]
RES, IMG = ROOT / "results", ROOT / "images"
COLOR = b.PROJECT["health-ad-compliance-checker"]


def main():
    IMG.mkdir(exist_ok=True)
    s = pd.read_csv(RES / "summary.csv").iloc[0]
    h = pd.read_csv(RES / "holdout_summary.csv").iloc[0]
    labels = ["Rule breaks the rules were written for", "New ads written after the rules", "Breaks with no tell-tale words"]
    vals = [s.clear_caught / s.clear_breaks, h.caught / h.breaks, s.hidden_caught / s.hidden_breaks]
    subs = [f"{s.clear_caught} of {s.clear_breaks} caught", f"{h.caught} of {h.breaks} caught", f"{s.hidden_caught} of {s.hidden_breaks} caught"]
    fig, ax = b.chart(height=3.7, label_in=3.0)
    b.titles(fig, "The rules catch half of new rule breaks, so a reviewer still matters",
             f"Share of made-up ads with a rule break that the rules flagged. No false alarms on {s.compliant_ads + h.compliant} compliant ads")
    b.hbar(ax, labels, vals, {1}, lambda v: f"{v:.0%}", COLOR, xmax=1.0, sublabels=subs)
    b.credit(fig, "made-up ads for five fictional health and wellness brands")
    b.note_after(ax, "0%", "a person has to catch these")
    b.save(fig, IMG / "01_what_the_rules_catch.png")


if __name__ == "__main__":
    main()
