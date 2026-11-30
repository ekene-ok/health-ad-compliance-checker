"""Optional AI reviewer: a Claude agent that reads the ad and the rule findings and judges what wording rules
can't, such as an implied health condition or a misleading overall impression.

Needs the anthropic package and an ANTHROPIC_API_KEY. Without them, the checker runs on rules alone.
The reviewer can add concerns and explain findings, but it cannot clear a rule finding: a person decides.
"""
import json
import os

from .rules import RULES

MODEL = os.environ.get("ADCHECK_MODEL", "claude-sonnet-5-5")
SYSTEM = """You review Facebook and Instagram ads for health and wellness businesses in Canada before launch.
Judge the ad against these rules, which a keyword checker has already applied:
{rules}

The keyword checker misses meaning. Look for what it can't see:
- copy that implies the viewer has a health condition or belongs to a group, even without naming it
  ("Feeling stuck on your path to parenthood?" implies infertility)
- an overall impression that promises a result, even without a number or the word "guarantee"
- claims that would need testing to prove
- anything unkind, fear-based or pressuring in a health context

Reply with JSON only: {{"verdict": "Pass" | "Revise" | "Reject", "concerns": [{{"rule": "<rule id or NEW>",
"quote": "<exact words from the ad>", "why": "<one sentence>", "fix": "<rewritten words>"}}]}}.
Only quote words that appear in the ad. Never clear a finding the checker made; you may add context to it."""


def available() -> bool:
    try:
        import anthropic  # noqa: F401
    except ImportError:
        return False
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def review(ad: dict, findings: list) -> dict:
    import anthropic
    rules = "\n".join(f"- {r.id} ({r.category}, {r.severity}): {r.explain}" for r in RULES)
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=MODEL, max_tokens=1200, system=SYSTEM.format(rules=rules),
        messages=[{"role": "user", "content": json.dumps({"ad": ad, "checker_findings": [
            {k: f[k] for k in ("rule", "severity", "field", "match")} for f in findings]}, indent=2)}])
    text = msg.content[0].text.strip().removeprefix("```json").removesuffix("```").strip()
    out = json.loads(text)
    # Guardrail: drop any concern that quotes words not in the ad
    blob = " ".join(str(v) for v in ad.values()).lower()
    out["concerns"] = [c for c in out.get("concerns", []) if c.get("quote", "").lower() in blob]
    return out
