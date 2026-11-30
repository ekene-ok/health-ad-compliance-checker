---
name: health-ad-compliance-review
description: Review Facebook and Instagram ads for health and wellness businesses in Canada against Meta ad policies, the Competition Act, the Assisted Human Reproduction Act and CASL, and suggest compliant rewrites. Use before an ad launches or when an ad is rejected.
---

# Health ad compliance review

An agent skill for Claude Code or any agent that can run Python. It pairs the keyword rules in this repo with the agent's own reading, because rules catch wording and miss meaning.

## Steps

1. Put the ad in a JSON file with any of: `primary`, `headline`, `description`, `image_text`, `form_questions` (list), `privacy_policy_url`, `consent_prechecked`
2. Run `python -m adcheck <file>.json` and read every finding
3. Read the ad yourself for what rules can't see:
   - Copy that implies the viewer has a condition or belongs to a group without naming it ("Feeling stuck on your path to parenthood?")
   - An overall impression of a guaranteed or fast result, even without numbers
   - Claims about results that would need testing to prove
   - Fear, shame or pressure in a health context
4. Report a verdict (Pass, Revise or Reject) with each issue, the exact words, the rule and source, and a rewrite
5. Never clear a rule finding yourself, and never invent facts in a rewrite (success rates, prices, wait times). Say what needs checking with the business

## Writing compliant rewrites

- Describe the service, never the viewer: "Support for people managing chronic pain", never "Is your back pain getting worse?"
- Offer a calm next step (a free call, a consultation), never a deadline
- Keep only claims the business can prove; remove superlatives
- In Canada, never mention payment, earnings or fees for surrogates or egg and sperm donors

## Limits

This is a checking aid, not legal advice. Policies change: check the linked sources before relying on a finding.
