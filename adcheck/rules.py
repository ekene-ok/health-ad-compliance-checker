"""Rules for health and wellness ads on Facebook and Instagram, aimed at Canada.

Each rule has a plain explanation, a suggested fix and the source it comes from. Severity:
  reject  breaks a Meta ad policy or Canadian law; don't run the ad until it's fixed
  revise  likely to get the ad rejected or needs proof on file; fix or document before launch
Rules can only catch wording. They cannot judge meaning, so every ad still needs a person (or the optional
AI reviewer) to check what the rules can't see.
"""
import re
from dataclasses import dataclass

META_ATTR = "https://transparency.meta.com/policies/ad-standards/objectionable-content/privacy-violations-personal-attributes/"
META_HEALTH = "https://transparency.meta.com/policies/ad-standards/restricted-goods-services/health-wellness"
META_SELF = "https://transparency.meta.com/policies/ad-standards/objectionable-content/personal-health-and-appearance"
META_OUTCOMES = "https://transparency.meta.com/policies/ad-standards/deceptive-content/unrealistic-outcomes"
COMPETITION = "https://competition-bureau.canada.ca/en/node/47"
AHRA = "https://laws-lois.justice.gc.ca/eng/acts/a-13.4/"
CASL = "https://laws-lois.justice.gc.ca/eng/acts/E-1.6/"

CONDITIONS = (r"infertil\w*|diabet\w*|depress\w*|anxi\w*|overweight|obes\w*|acne|eczema|psoriasis|pcos|endometriosis|"
              r"adhd|insomnia|chronic pain|back pain|hair loss|erectile|miscarriage|cancer|arthritis|ibs")
GROUPS = r"black|asian|latin[ao]|indigenous|south asian|queer|gay|lesbian|lgbtq\+?|trans|christian|muslim|jewish|single moms?"


@dataclass
class Rule:
    id: str
    category: str
    severity: str
    patterns: list
    explain: str
    fix: str
    source: str
    fields: tuple = ("primary", "headline", "description", "image_text")


RULES = [
    Rule("PA1", "Personal attributes", "reject",
         [rf"\b(you|your|you're|are you)\b[^.?!]{{0,40}}\b({CONDITIONS})\b", rf"\b({CONDITIONS})\b[^.?!]{{0,25}}\?",
          r"\bare you (struggling|suffering|living with|dealing with|tired of|trying to get pregnant)",
          r"\bdo you (have|suffer|struggle)", r"\byour (fertility|weight|diagnosis|condition|mental health|body)\b"],
         "The ad says or implies it knows something personal about the viewer, such as a health condition.",
         "Describe the service instead of the viewer: \"Support for people managing chronic pain\" rather than \"Is your back pain getting worse?\"",
         META_ATTR),
    Rule("PA2", "Personal attributes", "reject",
         [rf"\b({GROUPS})\b[^.?!]{{0,20}}\blike you\b", rf"\b(other|fellow) ({GROUPS})\b", rf"\bas an? ({GROUPS})\b"],
         "The ad implies the viewer belongs to a group (race, religion, sexuality or similar).",
         "Name who the service is for without addressing the viewer: \"A clinic for Black couples\" rather than \"Black couples like you\".",
         META_ATTR),
    Rule("SP1", "Negative self-image", "reject",
         [r"\b(embarrass\w*|ashamed|insecure|flabby|unsightly|ugly|gross|disgust\w*|muffin top|love handles|hate (your|the way you look))\b",
          r"\b(finally|feel) (confident|good) (in|about) your (body|skin)\b", r"\bget your body back\b"],
         "The ad uses or tries to create a negative feeling about the viewer's body or appearance.",
         "Lead with what the service does or how it helps, in neutral words.",
         META_SELF),
    Rule("UO1", "Unrealistic outcomes", "reject",
         [r"\blose \d+\s?(lbs?|pounds|kg|kilos)\b", r"\b(in|within) (just )?\d+ (days|weeks)\b",
          r"\b(guarantee[ds]?|guaranteed results|100% (effective|results|success))\b", r"\b(cure[sd]?|miracle|permanent(ly)? (fix|results))\b",
          r"\b(get pregnant|baby) (fast|guaranteed|in \d+)", r"\bresults? (overnight|instantly|instant)\b"],
         "The ad promises a specific health outcome, a timeframe or a guarantee.",
         "Describe the support and the process, not the result. Remove timeframes and guarantees.",
         META_OUTCOMES),
    Rule("PC1", "Claims that need proof", "revise",
         [r"\b\d{1,3}(\.\d)?\s?% (success|pregnancy|of (patients|clients|customers))", r"\bsuccess rates?\b",
          r"\b(clinically|scientifically) proven\b", r"\bproven to\b", r"\b\d+x (more|faster|better)\b",
          r"\b(\d+|two|three) times (more|faster|better|as likely)\b", r"\b(doctor|dermatologist|physician)[- ]recommended\b"],
         "A performance or results claim. In Canada it must be backed by adequate and proper testing done before the claim is made.",
         "Remove the claim, or keep a file of the testing that supports it and phrase it exactly as tested.",
         COMPETITION),
    Rule("PC2", "Claims that need proof", "revise",
         [r"(#1\b|\b(best|number one|top[- ]rated|leading|most trusted|world[- ]class)\b)"],
         "A superlative that the advertiser would have to prove.",
         "Replace it with a specific, checkable fact about the service.",
         COMPETITION),
    Rule("AH1", "Paying for surrogacy or donors", "reject",
         [r"\b(paid|get paid|earn|compensat\w*|cash|\$\d[\d,]*)[^.?!]{0,40}\b(surroga\w*|egg donors?|sperm donors?|donat\w* (eggs|sperm))\b",
          r"\b(surroga\w*|egg donors?|sperm donors?)\b[^.?!]{0,40}(paid|earn|compensat\w*|\bfees?\b|\$\d)",
          r"\b(sell|buy) (your )?(eggs|sperm)\b"],
         "Canada's Assisted Human Reproduction Act bans paying, offering to pay or advertising payment for surrogacy or for eggs and sperm. Only receipted expenses can be reimbursed.",
         "Talk about support, guidance and the legal process. Never mention payment, earnings or fees to surrogates or donors.",
         AHRA),
    Rule("RX1", "Prescription drugs", "revise",
         [r"\b(ozempic|wegovy|mounjaro|zepbound|semaglutide|tirzepatide|botox|xenical|clomid|letrozole|accutane|finasteride|viagra)\b"],
         "Names a prescription drug or a trademarked treatment. Meta needs prior written permission for prescription drug ads, and brand names are trademarks.",
         "Describe the service (for example, \"medical weight management\") without naming the drug, or get Meta's permission first.",
         META_HEALTH),
    Rule("BA1", "Before and after", "revise",
         [r"\bbefore[- ](and|&)[- ]after\b", r"\btransformations?\b", r"\bside[- ]by[- ]side\b"],
         "Before-and-after images and claims are restricted for weight loss and some cosmetic treatments; the rules depend on the category.",
         "Check the current Meta health and wellness policy for your category, or use an image of the service instead.",
         META_HEALTH),
    Rule("UP1", "Pressure tactics", "revise",
         [r"\b(act now|last chance|limited (spots|time|availability)|only \d+ (spots|left)|before it's too late|don't wait|hurry)\b",
          r"\b(clock is ticking|biological clock|running out of time)\b"],
         "Pressure or fear in a health context. Meta treats sensational, time-pressured health ads as clickbait, and it reads as unkind.",
         "Give people a calm reason to act, such as a free first conversation.",
         META_HEALTH),
    Rule("LF1", "Lead form", "revise",
         [r"\b(diagnos\w*|medical history|medications?|conditions?|symptoms?|how long have you been trying|prescription|weight|bmi|pregnan\w*)\b"],
         "The sign-up form asks for health information. Ads must not ask for private information, and health details are sensitive under Canadian privacy law.",
         "Ask about timing or interest instead (for example, \"When are you hoping to start?\") and collect health details later, in a secure setting.",
         META_ATTR, fields=("form_questions",)),
]

FORM_RULES = [
    ("LF2", "Lead form", "reject", lambda ad: ad.get("consent_prechecked") is True,
     "The email consent box is ticked by default. Canada's anti-spam law requires people to opt in themselves.",
     "Leave the consent box unticked and optional.", CASL),
    ("LF3", "Lead form", "revise", lambda ad: bool(ad.get("form_questions")) and not ad.get("privacy_policy_url"),
     "The ad collects contact details but has no privacy policy link. Meta requires one for lead forms.",
     "Add a link to a privacy policy that explains how the details will be used.", META_ATTR),
]


def check(ad: dict) -> list:
    """Return a list of findings for one ad: dicts with rule, category, severity, field, match, explain, fix, source."""
    found = []
    for r in RULES:
        for field in r.fields:
            text = ad.get(field) or ""
            if isinstance(text, list):
                text = " | ".join(text)
            for p in r.patterns:
                m = re.search(p, text, flags=re.I)
                if m:
                    found.append(dict(rule=r.id, category=r.category, severity=r.severity, field=field, match=m.group(0),
                                      explain=r.explain, fix=r.fix, source=r.source))
                    break
    for rid, cat, sev, test, explain, fix, source in FORM_RULES:
        if test(ad):
            found.append(dict(rule=rid, category=cat, severity=sev, field="form", match="", explain=explain, fix=fix, source=source))
    return found


def verdict(findings: list) -> str:
    if any(f["severity"] == "reject" for f in findings):
        return "Reject"
    return "Revise" if findings else "Pass"
