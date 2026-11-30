# Will this health ad get rejected, or break the law?

**In one line:** this checker flags health ad wording that gets ads rejected. It caught half of the rule breaks in new ads, with no false alarms.

Try it: [paste an ad into the live checker](https://health-ad-compliance-checker.streamlit.app/)

Clinics, physios, dietitians and counsellors in Canada face strict rules when they advertise on Facebook and Instagram. An ad can't suggest it knows the viewer has a condition. It can't promise results, make claims it can't prove, or offer to pay surrogates. This tool reads the ad text and sign-up form, says what is wrong, explains the rule and suggests a rewrite. I tested it on 125 made-up ads for five fictional brands.

## What I found

- **It catches the clear cases:** all 46 ads with a known kind of rule break were flagged, in 10 categories
- **It never cried wolf:** none of the 50 ads that follow the rules were flagged
- **It misses meaning:** on 16 new ads written after the rules were done, it caught 8. Ads that break a rule without the usual words were missed every time (0 of 13). "Feeling stuck on your path to parenthood?" still implies infertility
- **So it speeds a person up:** it clears the obvious problems in seconds, so the reviewer can focus on tone and meaning

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="images/01_what_the_rules_catch_dark.png">
  <img alt="The rules catch half of new rule breaks" src="images/01_what_the_rules_catch.png">
</picture>

**How to read it:** each bar is the share of rule-breaking ads the checker flagged. Grey is the set it was built for. Purple is the honest test: new ads it had never seen.

## What I'd do

1. Run every health ad through the checker before it goes to review
2. Have a person read every ad anyway, looking for implied conditions, pressure and promised results
3. Add each rejected ad from real campaigns to the test set, and widen the rules when a pattern repeats

## Why it matters

A rejected ad can stall a campaign for days, and repeated rejections can restrict an ad account. Paying a surrogate or donor is a crime in Canada. Ticking the email consent box for someone breaks anti-spam law, which carries fines.

## Words used here

- **Rule break:** wording that goes against a Facebook and Instagram ad policy or a Canadian law
- **False alarm:** an ad that follows the rules but gets flagged anyway
- **Sign-up form:** the short form people fill in from the ad to ask for a call

<details>
<summary><b>The full analysis: method, detail and how to run it</b> (for technical readers)</summary>

### Rules and sources

`adcheck/rules.py` holds 13 rules as plain data (id, category, severity, regex patterns, explanation, fix, source link). Severity is `reject` (likely rejection or a legal breach) or `revise` (likely to be flagged, or needs proof on file).

| Category | Rules | Severity | Source |
|---|---|---|---|
| Personal attributes | PA1, PA2 | reject | [Meta: personal attributes](https://transparency.meta.com/policies/ad-standards/objectionable-content/privacy-violations-personal-attributes/) |
| Negative self-image | SP1 | reject | [Meta: personal health and appearance](https://transparency.meta.com/policies/ad-standards/objectionable-content/personal-health-and-appearance) |
| Unrealistic outcomes | UO1 | reject | [Meta: unrealistic outcomes](https://transparency.meta.com/policies/ad-standards/deceptive-content/unrealistic-outcomes) |
| Claims that need proof | PC1, PC2 | revise | [Competition Bureau: performance claims](https://competition-bureau.canada.ca/en/node/47) |
| Paying for surrogacy or donors | AH1 | reject | [Assisted Human Reproduction Act](https://laws-lois.justice.gc.ca/eng/acts/a-13.4/) |
| Prescription drugs | RX1 | revise | [Meta: health and wellness](https://transparency.meta.com/policies/ad-standards/restricted-goods-services/health-wellness) |
| Before and after | BA1 | revise | Meta: personal health and appearance (rules now vary by category) |
| Pressure tactics | UP1 | revise | Meta: personal health and appearance |
| Lead form | LF1, LF2, LF3 | revise or reject | Meta: personal attributes; [CASL](https://laws-lois.justice.gc.ca/eng/acts/E-1.6/) |

The verdict is Reject if any `reject` finding exists, Revise if only `revise` findings exist, otherwise Pass. Policies change; check the sources before relying on a finding.

### How it was tested

- `src/make_test_set.py` writes 101 labelled ads (`data/test_ads.json`) for five fictional brands (Northbloom Fertility, Clearleaf Skin Clinic, Steadyline Physio, Brightpath Nutrition, Kindred Counselling): 42 compliant, 46 clear breaks and 13 hidden breaks with no trigger words. Eight are lead-form cases
- The rules were tuned on this set, so its 100% clear-case score is a ceiling, not an estimate
- `data/holdout_ads.json` holds 24 ads written after the rules were frozen, run once by `src/evaluate_holdout.py` and never tuned against: 8 of 16 breaks caught in the right category (10 of 16 flagged for something), 0 false alarms on 8 compliant ads

| Test | Ads with a break | Caught | Compliant ads | False alarms |
|---|---|---|---|---|
| Clear breaks (tuning set) | 46 | 46 | 42 | 0 |
| Hidden breaks (tuning set) | 13 | 0 | | |
| New ads (held out) | 16 | 8 | 8 | 0 |

Misses on the held-out set included "Hate how your jeans fit lately?", "Rated the top fertility consultants in Ontario", "Egg donation: $5,000 for your time" and "Look 10 years younger after one session". Full rows are in `results/holdout.csv`. With 16 held-out breaks the catch rate is rough: anywhere from about 25% to 75% would be plausible.

### The optional AI reviewer agent

`adcheck/reviewer.py` sends the ad and the rule findings to Claude (model set by `ADCHECK_MODEL`) and asks for implied meaning the rules miss. Guardrails: it can add concerns but can't clear a rule finding, and any concern quoting words that aren't in the ad is dropped. It runs only with the `anthropic` package and an `ANTHROPIC_API_KEY`. In the hosted app, the key goes in the app's Secrets; the app then says "AI reviewer: on" under the results and allows five reviews per visit, so a public link can't run up the bill. **It was not evaluated here**; the numbers above are the rules alone. The natural next test is the same held-out set with the reviewer on.

`skill/SKILL.md` packages the same workflow as an agent skill: run the checker, read the ad for meaning, report a verdict with rewrites, and never invent facts.

### How to run it

```bash
pip install -r requirements.txt
python src/make_test_set.py        # labelled test ads
python src/evaluate.py             # results/evaluation.csv, by_category.csv, summary.csv
python src/evaluate_holdout.py     # results/holdout.csv, holdout_summary.csv
python src/make_charts.py          # images/
python -m adcheck examples/ads.json            # add --ai for the reviewer, --strict to fail on Reject
python -m pytest tests
streamlit run app.py
```

An ad file is JSON (one ad or a list) with any of `primary`, `headline`, `description`, `image_text`, `form_questions`, `privacy_policy_url`, `consent_prechecked`.

### Limits

- Reads text only: images, landing pages and targeting still need a person
- English only
- All ads are made up; real rejected ads would make a better test set
- A checking aid, not legal advice

### Tools

Python, regular expressions, pandas, matplotlib, Streamlit, pytest, and the Anthropic API for the optional reviewer.

</details>

MIT licence. Made by [Ekene Okafor](https://linkedin.com/in/cnokafor).
