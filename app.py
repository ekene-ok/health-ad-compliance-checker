"""Paste a health or wellness ad and see what would get it rejected, and how to fix it.

Run locally:  streamlit run app.py
"""
import html
import streamlit as st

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

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&display=swap');
html, body, .stApp, .stMarkdown p, h1, h2, h3, label, button p, input, textarea {{ font-family: {FONTS}; }}
header[data-testid="stHeader"], [data-testid="stToolbar"], footer {{ display: none; }}
.block-container {{ padding-top: 2.5rem; max-width: 780px; }}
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
.note {{ color: {MUTED}; font-size: 0.9rem; }}
.foot {{ border-top: 1px solid {RULE}; margin-top: 3rem; padding-top: 1rem; color: {MUTED}; font-size: 0.92rem; }}
.foot a, .finding a {{ color: {INK}; }}
</style>""", unsafe_allow_html=True)


def use_example():
    ex = EXAMPLES.get(st.session_state.example)
    if ex:
        for k, v in ex.items():
            st.session_state[k] = v


for k, v in EXAMPLES["Fertility clinic"].items():
    st.session_state.setdefault(k, v)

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

found = check(ad)
v = verdict(found)
must = sum(f["severity"] == "reject" for f in found)
big = {"Reject": f"This ad would likely be rejected.", "Revise": "This ad needs changes before it runs.",
       "Pass": "No problems found by the rules."}[v]
why = {"Reject": f"{must} issue{'s' if must != 1 else ''} break{'s' if must == 1 else ''} a Meta policy or Canadian law. Fix {'them' if must != 1 else 'it'} before launching.",
       "Revise": "Nothing breaks a rule outright, but some wording is likely to be flagged or needs proof on file.",
       "Pass": "The rules only read wording. Still check the image, the landing page and that the ad targets adults."}[v]
st.markdown(f"<div class='verdict'><div class='big'>{big}</div><div class='why'>{why}</div></div>", unsafe_allow_html=True)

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
st.markdown("""<div class='foot'>Made by Ekene Okafor. Read the <a href="https://github.com/ekene-ok/health-ad-compliance-checker">rules, tests and code on GitHub</a>,
or <a href="https://linkedin.com/in/cnokafor">connect on LinkedIn</a>.</div>""", unsafe_allow_html=True)
