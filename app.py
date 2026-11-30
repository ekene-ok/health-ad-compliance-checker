"""Paste a health or wellness ad and see what would get it rejected, and how to fix it.

Run locally:  streamlit run app.py
"""
import html
import streamlit as st

import site_shell

from adcheck import check, verdict
from adcheck import reviewer

st.set_page_config(page_title="Will this health ad pass?", page_icon="🩺", layout="centered", initial_sidebar_state="collapsed")
HL, INK, MUTED, RULE = "#7048b6", "#211d2b", "#615c6b", "#e5e3ea"
SEV = {"reject": ("#b3261e", "Must fix"), "revise": ("#8a5a00", "Should fix")}
FONTS = "'Hanken Grotesk', Helvetica, Arial, sans-serif"
EXAMPLES = {
    "Write my own": dict(primary="", headline="", image_text="", form=""),
    "Fertility clinic": dict(primary="Are you struggling to get pregnant? Our clinic has a 65% success rate. Book today, only 3 spots left this month.",
                             headline="Get pregnant fast", image_text="", form="How long have you been trying to conceive?"),
    "Skin clinic": dict(primary="Embarrassed by your skin? See our before and after gallery and book Botox from $10 a unit.",
                        headline="Toronto's #1 skin clinic", image_text="Flawless skin", form=""),
    "Compliant example": dict(primary="A free call with our fertility nurse to talk through options, costs and timelines. No obligation.",
                              headline="Book a free nurse call", image_text="Talk to a nurse first", form="When are you hoping to start?"),
}
# Hand-written rewrites of the two problem examples, shown beside the original. Both pass the rules.
REWRITES = {
    "Fertility clinic": dict(primary="A free call with our fertility nurse to talk through your options, costs and timelines. No pressure, no obligation.",
                             headline="Book a free nurse call", image_text="", form="When are you hoping to start?"),
    "Skin clinic": dict(primary="Book a consultation with a registered nurse to talk through treatments that suit your goals. Prices for every treatment are on our website.",
                        headline="Skin consultations in Toronto", image_text="Talk to a nurse first", form=""),
}
MARK = {"reject": "#b3261e", "revise": "#b07a12"}

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&display=swap');
html, body, .stApp, .stMarkdown p, h1, h2, h3, label, button p, input, textarea {{ font-family: {FONTS}; }}
header[data-testid="stHeader"], [data-testid="stToolbar"], footer {{ display: none; }}
.block-container {{ padding-top: 2.5rem; max-width: 900px; }}
h1 {{ font-weight: 700; letter-spacing: -0.02em; font-size: 2.35rem; line-height: 1.1; color: {INK}; }}
p, li {{ color: {INK}; font-size: 1.02rem; line-height: 1.55; }}
.sub {{ color: {MUTED}; font-size: 1.1rem; margin-top: -0.6rem; max-width: 62ch; }}
.verdict {{ border-left: 4px solid {HL}; padding: 0.4rem 0 0.4rem 1.1rem; margin: 1.6rem 0 1.2rem; }}
.verdict .big {{ font-size: 1.6rem; font-weight: 600; line-height: 1.25; color: {INK}; }}
.verdict .why {{ color: {MUTED}; margin-top: 0.4rem; }}
.finding {{ padding: 0.9rem 0; border-top: 1px solid {RULE}; }}
.finding .tag {{ font-size: 0.85rem; font-weight: 600; }}
.finding .q {{ background: #f3f0f8; padding: 0 0.3rem; border-radius: 3px; }}
.finding .fix {{ color: {MUTED}; margin-top: 0.3rem; }}
.visually-hidden {{ position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }}
.note {{ color: {MUTED}; font-size: 0.9rem; }}
.finding a {{ color: {INK}; }}
.post {{ max-width: 380px; border: 1px solid {RULE}; border-radius: 14px; background: #fff; overflow: hidden;
         box-shadow: 0 1px 2px rgba(33, 29, 43, 0.06), 0 8px 24px rgba(33, 29, 43, 0.07); }}
.post-head {{ display: flex; gap: 0.6rem; align-items: center; padding: 0.75rem 0.9rem 0.5rem; }}
.avatar {{ width: 2.1rem; height: 2.1rem; border-radius: 50%; background: {HL}; color: #fff; font-weight: 700;
           display: flex; align-items: center; justify-content: center; }}
.post-head .name {{ font-weight: 600; font-size: 0.95rem; color: {INK}; line-height: 1.2; }}
.post-head .spons {{ font-size: 0.8rem; color: {MUTED}; }}
.post-text {{ padding: 0.2rem 0.9rem 0.8rem; font-size: 0.97rem; line-height: 1.5; color: {INK}; }}
.post-img {{ aspect-ratio: 1 / 1; background: #ece7f5; display: flex; align-items: center; justify-content: center;
             padding: 1.5rem; text-align: center; font-size: 1.7rem; font-weight: 700; line-height: 1.15; color: #3b2a63; }}
.post-img.empty {{ aspect-ratio: 1.91 / 1; font-size: 0.95rem; font-weight: 500; color: {MUTED}; }}
.post-cta {{ display: flex; justify-content: space-between; align-items: center; gap: 0.8rem; padding: 0.75rem 0.9rem;
             background: #f6f5f8; }}
.post-cta .h {{ font-weight: 600; font-size: 0.97rem; color: {INK}; line-height: 1.3; }}
.post-cta .btn {{ flex: none; background: #e4e2e8; color: {INK}; font-weight: 600; font-size: 0.88rem;
                  padding: 0.4rem 0.8rem; border-radius: 6px; }}
.post-form {{ max-width: 380px; margin-top: 0.8rem; font-size: 0.93rem; color: {MUTED}; }}
.post-form b {{ color: {INK}; font-weight: 600; }}
mark.flag {{ background: transparent; color: inherit; text-decoration: underline wavy; text-decoration-thickness: 1.5px;
             text-underline-offset: 3px; }}
.key {{ max-width: 380px; margin-top: 0.7rem; font-size: 0.88rem; color: {MUTED}; }}
.key span {{ text-decoration: underline wavy; text-underline-offset: 3px; }}
.passes {{ max-width: 380px; margin-top: 0.7rem; font-size: 0.9rem; color: #2f6b3a; font-weight: 600; }}
{site_shell.css(INK, MUTED, RULE)}
</style>""", unsafe_allow_html=True)


def use_example():
    ex = EXAMPLES.get(st.session_state.example)
    if ex:
        for k, v in ex.items():
            st.session_state[k] = v


for k, v in EXAMPLES["Fertility clinic"].items():
    st.session_state.setdefault(k, v)

st.markdown(site_shell.masthead(), unsafe_allow_html=True)
st.title("Will this health ad pass?")
st.markdown("<p class='sub'>Paste a Facebook or Instagram ad for a health or wellness business in Canada. You'll see "
            "what could get it rejected or break the law, and how to reword it.</p>", unsafe_allow_html=True)
st.segmented_control("Try an example", list(EXAMPLES), key="example", default="Fertility clinic", on_change=use_example)
st.text_area("Main ad text", key="primary", height=100)
c1, c2 = st.columns(2)
c1.text_input("Headline", key="headline")
c2.text_input("Words on the image", key="image_text")
st.text_input("Sign-up form questions (optional)", key="form", help="Separate several questions with a semicolon")

ad = {"primary": st.session_state.primary, "headline": st.session_state.headline, "image_text": st.session_state.image_text,
      "form_questions": [q.strip() for q in st.session_state.form.split(";") if q.strip()],
      "privacy_policy_url": "provided"}
if not any([ad["primary"], ad["headline"], ad["image_text"]]):
    st.markdown("<p class='note'>Add some ad text to check it.</p>", unsafe_allow_html=True)
    st.stop()

def marked(text: str, field: str, findings: list) -> str:
    """The text, HTML-escaped, with every flagged phrase underlined in its severity colour."""
    sev = [None] * len(text)
    low = text.lower()
    for f in findings:
        if f["field"] != field or not f["match"]:
            continue
        m, start = f["match"].lower(), 0
        while (i := low.find(m, start)) != -1:
            for j in range(i, i + len(m)):
                if sev[j] != "reject":
                    sev[j] = f["severity"]
            start = i + len(m)
    out, i = [], 0
    while i < len(text):
        j = i
        while j < len(text) and sev[j] == sev[i]:
            j += 1
        chunk = html.escape(text[i:j])
        if sev[i]:
            word = "Must fix" if sev[i] == "reject" else "Should fix"
            chunk = (f"<mark class='flag' style='text-decoration-color:{MARK[sev[i]]}' title='{word}'>{chunk}"
                     f"<span class='visually-hidden'> ({word.lower()})</span></mark>")
        out.append(chunk)
        i = j
    return "".join(out)


def post(a: dict, findings: list) -> str:
    """The ad drawn as a phone-sized feed post."""
    img = a.get("image_text", "")
    img_html = (f"<div class='post-img'>{marked(img, 'image_text', findings)}</div>" if img
                else "<div class='post-img empty'>Your image</div>")
    form = "".join(f"<div><b>Form question:</b> {marked(q, 'form_questions', findings)}</div>" for q in a.get("form_questions", []))
    return (f"<div class='post'><div class='post-head'><span class='avatar' aria-hidden='true'>A</span>"
            f"<div><div class='name'>Your clinic</div><div class='spons'>Sponsored</div></div></div>"
            f"<div class='post-text'>{marked(a.get('primary', ''), 'primary', findings) or '&nbsp;'}</div>{img_html}"
            f"<div class='post-cta'><div class='h'>{marked(a.get('headline', ''), 'headline', findings)}</div>"
            f"<span class='btn'>Book now</span></div></div>"
            + (f"<div class='post-form'>{form}</div>" if form else ""))


found = check(ad)
v = verdict(found)
must = sum(f["severity"] == "reject" for f in found)
big = {"Reject": f"This ad would likely be rejected.", "Revise": "This ad needs changes before it runs.",
       "Pass": "No problems found by the rules."}[v]
why = {"Reject": f"{must} issue{'s' if must != 1 else ''} break{'s' if must == 1 else ''} a Meta policy or Canadian law. Fix {'them' if must != 1 else 'it'} before launching.",
       "Revise": "Nothing breaks a rule outright, but some wording is likely to be flagged or needs proof on file.",
       "Pass": "The rules only read wording. Still check the image, the landing page and that the ad targets adults."}[v]
st.markdown(f"<div class='verdict'><div class='big'>{big}</div><div class='why'>{why}</div></div>", unsafe_allow_html=True)

left_col, right_col = st.columns([1, 1.15], gap="large")
with left_col:
    ex_name = st.session_state.get("example")
    rewrite = REWRITES.get(ex_name)
    as_example = rewrite and all(st.session_state[k] == v for k, v in EXAMPLES[ex_name].items())
    view = st.segmented_control("Show", ["As written", "Rewritten"], default="As written", key="view",
                                label_visibility="collapsed") if as_example else "As written"
    if view == "Rewritten":
        new = {**rewrite, "form_questions": [rewrite["form"]] if rewrite["form"] else []}
        st.markdown(post(new, []), unsafe_allow_html=True)
        st.markdown("<div class='passes'>This version passes the rules.</div>", unsafe_allow_html=True)
    else:
        st.markdown(post(ad, found), unsafe_allow_html=True)
        if any(f["match"] for f in found):
            st.markdown(f"<div class='key'><span style='text-decoration-color:{MARK['reject']}'>Red</span>: must fix. "
                        f"<span style='text-decoration-color:{MARK['revise']}'>Amber</span>: should fix.</div>",
                        unsafe_allow_html=True)
with right_col:
    if not found:
        st.markdown("<p class='note'>Nothing flagged.</p>", unsafe_allow_html=True)
    for f in sorted(found, key=lambda f: f["severity"] != "reject"):
        color, label = SEV[f["severity"]]
        quote = f" <span class='q'>{html.escape(f['match'])}</span>" if f["match"] else ""
        st.markdown(f"""<div class='finding'><span class='tag' style='color:{color}'>{label}: {f['category']}</span>{quote}
<div>{f['explain']} <a href="{f['source']}">Source</a></div><div class='fix'>{f['fix']}</div></div>""", unsafe_allow_html=True)

MAX_REVIEWS = 5  # per visitor session, so a public app can't run up the API bill
st.session_state.setdefault("reviews_used", 0)
left = MAX_REVIEWS - st.session_state.reviews_used
if not reviewer.available():
    st.markdown("<p class='note' style='margin-top:1.2rem'>AI reviewer: off. These results come from the rules only.</p>",
                unsafe_allow_html=True)
elif left <= 0:
    st.markdown("<p class='note' style='margin-top:1.2rem'>AI reviewer: on, but you've used all your reviews for this visit.</p>",
                unsafe_allow_html=True)
else:
    st.markdown(f"<p class='note' style='margin-top:1.2rem'>AI reviewer: on. It reads for meaning the rules miss "
                f"({left} review{'s' if left != 1 else ''} left this visit).</p>", unsafe_allow_html=True)
    if st.button("Ask the AI reviewer for a second look"):
        st.session_state.reviews_used += 1
        try:
            with st.spinner("Reviewing"):
                r = reviewer.review(ad, found)
        except Exception:
            st.markdown("<p class='note'>The AI reviewer couldn't be reached. Try again in a minute.</p>", unsafe_allow_html=True)
            r = None
        if r is not None and not r["concerns"]:
            st.markdown("<p class='note'>The AI reviewer found nothing beyond the rules above.</p>", unsafe_allow_html=True)
        for c in (r or {}).get("concerns", []):
            st.markdown(f"<div class='finding'><span class='tag' style='color:{HL}'>AI reviewer</span> <span class='q'>{html.escape(c['quote'])}</span>"
                        f"<div>{html.escape(c['why'])}</div><div class='fix'>{html.escape(c['fix'])}</div></div>", unsafe_allow_html=True)

st.markdown("<p class='note' style='margin-top:1.5rem'>Rules catch wording, not meaning. In testing they caught about half "
            "of rule breaks in ads they hadn't seen, with no false alarms, so a person should still read every ad. "
            "This is a checking aid, not legal advice.</p>", unsafe_allow_html=True)
st.markdown(site_shell.footer("health-ad-compliance-checker", "rules, tests and code on GitHub",
                               ""), unsafe_allow_html=True)
