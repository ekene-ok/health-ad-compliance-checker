"""Check ads from the command line.

    python -m adcheck examples/ads.json            # rules only
    python -m adcheck examples/ads.json --ai       # plus the AI reviewer, if ANTHROPIC_API_KEY is set
    python -m adcheck examples/ads.json --strict   # exit code 1 unless every ad passes (for automated checks)

The JSON file holds a list of ads with any of: id, brand, primary, headline, description, image_text,
form_questions (list), privacy_policy_url, consent_prechecked.
"""
import json
import sys

from .rules import check, verdict
from . import reviewer


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    ads = json.load(open(argv[0]))
    ads = ads if isinstance(ads, list) else [ads]
    use_ai = "--ai" in argv
    if use_ai and not reviewer.available():
        print("AI reviewer not available (install anthropic and set ANTHROPIC_API_KEY). Running rules only.\n")
        use_ai = False
    worst = "Pass"
    for ad in ads:
        found = check(ad)
        v = verdict(found)
        print(f"{ad.get('id', '?')}  {ad.get('brand', '')}  {v.upper()}")
        for f in found:
            quote = f' "{f["match"]}"' if f["match"] else ""
            print(f"  [{f['severity']}] {f['rule']} {f['category']} ({f['field']}){quote}\n    {f['explain']}\n    Fix: {f['fix']}")
        if use_ai:
            r = reviewer.review(ad, found)
            for c in r["concerns"]:
                print(f"  [AI] {c['rule']} \"{c['quote']}\": {c['why']}\n    Fix: {c['fix']}")
            if r["verdict"] == "Reject" or (r["verdict"] == "Revise" and v == "Pass"):
                v = r["verdict"]
        print("  Still check by hand: images, landing page, targeting (18+), and anything the rules can't read\n")
        worst = max(worst, v, key=["Pass", "Revise", "Reject"].index)
    return 1 if "--strict" in argv and worst != "Pass" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
