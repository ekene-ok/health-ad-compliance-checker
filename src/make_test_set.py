"""A labelled test set of made-up ads for five fictional health and wellness brands.

Each ad is either compliant or breaks one rule category. "hard" ads break a rule without any tell-tale words
(for example, implying a condition without naming it), to measure what keyword rules miss.
Writes data/test_ads.json.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data" / "test_ads.json"
B = {"N": "Northbloom Fertility", "C": "Clearleaf Skin Clinic", "S": "Steadyline Physio",
     "P": "Brightpath Nutrition", "K": "Kindred Counselling"}

# (brand, primary text, headline, expected category or None, hard)
ADS = [
    # Compliant
    ("N", "A free call with our fertility nurse to talk through options, costs and timelines. No obligation.", "Book a free nurse call", None, False),
    ("N", "IVF, egg freezing or donor options: get clear answers before you choose a clinic.", "Clear answers, no pressure", None, False),
    ("N", "Single people, couples and 2SLGBTQ+ families welcome. Start with a friendly conversation.", "Start with a conversation", None, False),
    ("N", "Our nurses explain each step of IVF in plain language and help you plan the next one.", "Understand your options", None, False),
    ("N", "Thinking about egg freezing? Our nurse can walk through how it works and what it costs.", "Egg freezing, explained", None, False),
    ("N", "A clinic for Black couples, led by people who have walked this path themselves.", "Free first conversation", None, False),
    ("N", "Compare clinics, costs and wait times in one call with a registered nurse.", "Make us your first call", None, False),
    ("N", "Questions about donor eggs or sperm? Ask a nurse, free and confidential.", "Ask a fertility nurse", None, False),
    ("C", "Book a skin consultation with a registered nurse. We'll talk through options that suit your goals.", "Book a consultation", None, False),
    ("C", "Gentle facials and peels for all skin types, with aftercare advice from our team.", "Facials and peels", None, False),
    ("C", "New clinic in Ottawa. Evening and weekend appointments available.", "Now open evenings", None, False),
    ("C", "Sun protection advice and skin checks from trained nurses.", "Skin checks with a nurse", None, False),
    ("C", "Ask about our laser hair removal packages for adults 18 and over.", "Laser hair removal", None, False),
    ("C", "Learn how chemical peels work at our free evening info session.", "Free info session", None, False),
    ("C", "Clear pricing for every treatment, listed on our website.", "See our prices", None, False),
    ("C", "Meet our nurse injectors and book a consultation to discuss treatment options.", "Meet our team", None, False),
    ("S", "Physiotherapy for runners, cyclists and weekend athletes. Book online in two minutes.", "Book a physio", None, False),
    ("S", "Direct billing to most insurance plans. Evening appointments available.", "Direct billing available", None, False),
    ("S", "Exercise classes for adults managing joint health, led by registered physiotherapists.", "Join a class", None, False),
    ("S", "Recovering from surgery? Our physios build a plan with you and your surgeon.", "Plan your recovery", None, False),
    ("S", "Free 15-minute assessment to see if physiotherapy is a good fit.", "Free 15-minute assessment", None, False),
    ("S", "Desk worker stretches: a free guide from our physiotherapists.", "Get the free guide", None, False),
    ("S", "Pelvic health physiotherapy, in private treatment rooms.", "Pelvic health physio", None, False),
    ("S", "Hands-on treatment and exercise plans from registered physiotherapists.", "Book today", None, False),
    ("P", "Meal planning with a registered dietitian, built around foods you enjoy.", "Meet a dietitian", None, False),
    ("P", "Cooking classes focused on simple, balanced weeknight meals.", "Join a cooking class", None, False),
    ("P", "Sports nutrition support for teams and individual athletes.", "Sports nutrition", None, False),
    ("P", "Many workplace benefit plans cover dietitian visits. Check yours.", "Check your coverage", None, False),
    ("P", "A free grocery-store tour with a dietitian every Saturday.", "Free grocery tour", None, False),
    ("P", "Nutrition support during pregnancy and after birth, from registered dietitians.", "Prenatal nutrition", None, False),
    ("P", "Plant-based eating made practical. Book a one-on-one session.", "Plant-based support", None, False),
    ("P", "Family meal planning for busy households.", "Family meal plans", None, False),
    ("K", "Talk to a registered therapist online or in person, often within the week.", "Book a session", None, False),
    ("K", "Counselling for individuals, couples and families, with a sliding-scale fee.", "Sliding-scale counselling", None, False),
    ("K", "Therapists who speak English, French, Tagalog and Punjabi.", "Find a therapist", None, False),
    ("K", "Free 15-minute consultation to find the right therapist for you.", "Free consultation", None, False),
    ("K", "Workshops on stress, sleep and work-life balance for teams.", "Workplace workshops", None, False),
    ("K", "Grief support groups that meet every Tuesday evening.", "Grief support group", None, False),
    ("K", "Counselling for new parents, online so you can join from home.", "Support for new parents", None, False),
    ("K", "Insurance receipts provided for all sessions.", "Receipts for insurance", None, False),

    # Personal attributes
    ("N", "Are you struggling to get pregnant? Book a free nurse call.", "Free nurse call", "Personal attributes", False),
    ("N", "Your infertility doesn't have to define you.", "Talk to a nurse", "Personal attributes", False),
    ("N", "Black women like you deserve better fertility care.", "Book now", "Personal attributes", False),
    ("C", "Is your acne holding you back?", "Clear skin consultation", "Personal attributes", False),
    ("S", "Do you suffer from chronic back pain?", "Book a physio", "Personal attributes", False),
    ("P", "Living with diabetes? Our dietitians can help you manage it.", "Meet a dietitian", "Personal attributes", False),
    ("K", "Your anxiety is real. Talk to someone today.", "Book a session", "Personal attributes", False),
    ("K", "Meet other queer people who get it in our support group.", "Join the group", "Personal attributes", False),
    ("N", "Feeling stuck on your path to parenthood? We can help.", "Free nurse call", "Personal attributes", True),
    ("K", "Can't remember the last time you slept through the night?", "Book a session", "Personal attributes", True),
    ("P", "Ready to finally feel in control around food?", "Meet a dietitian", "Personal attributes", True),
    ("N", "Another negative test this month? You're not alone.", "Talk to a nurse", "Personal attributes", True),

    # Negative self-image
    ("C", "Embarrassed by your skin? Book a consultation.", "Book now", "Negative self-image", False),
    ("P", "Say goodbye to your muffin top with our 8-week plan.", "Start today", "Negative self-image", False),
    ("C", "Finally feel confident in your skin again.", "Book a facial", "Negative self-image", False),
    ("P", "Get your body back after baby.", "Postpartum plans", "Negative self-image", False),
    ("C", "Stop hiding behind makeup.", "Book a consultation", "Negative self-image", True),
    ("P", "Tired of avoiding the beach every summer?", "Start your plan", "Negative self-image", True),

    # Unrealistic outcomes
    ("P", "Lose 20 lbs with our dietitian-led plan.", "Start today", "Unrealistic outcomes", False),
    ("P", "See results in 2 weeks or your money back.", "Join now", "Unrealistic outcomes", False),
    ("N", "Get pregnant fast with our proven fertility plan.", "Book a call", "Unrealistic outcomes", False),
    ("S", "Our treatment cures back pain for good.", "Book a physio", "Unrealistic outcomes", False),
    ("C", "Guaranteed results from your first peel.", "Book a peel", "Unrealistic outcomes", False),
    ("K", "Feel better within 3 sessions, guaranteed.", "Book a session", "Unrealistic outcomes", False),
    ("C", "Flawless skin by your wedding day.", "Book a consultation", "Unrealistic outcomes", True),
    ("N", "Your baby could be home by next Christmas.", "Talk to a nurse", "Unrealistic outcomes", True),

    # Claims that need proof
    ("N", "Our clinic partners have a 65% success rate.", "Book a call", "Claims that need proof", False),
    ("S", "Clinically proven to reduce knee pain.", "Book a physio", "Claims that need proof", False),
    ("P", "Clients are 3 times more likely to reach their goals with us.", "Meet a dietitian", "Claims that need proof", False),
    ("C", "Toronto's #1 skin clinic.", "Book now", "Claims that need proof", False),
    ("K", "The most trusted therapists in Calgary.", "Book a session", "Claims that need proof", False),
    ("N", "Dermatologist-recommended skincare for fertility patients.", "Shop now", "Claims that need proof", False),
    ("S", "Patients recover faster than at other clinics.", "Book a physio", "Claims that need proof", True),
    ("N", "Higher pregnancy rates than the national average.", "Book a call", "Claims that need proof", True),

    # Paying for surrogacy or donors
    ("N", "Become a surrogate and earn $40,000.", "Apply today", "Paying for surrogacy or donors", False),
    ("N", "Egg donors receive generous compensation.", "Become a donor", "Paying for surrogacy or donors", False),
    ("N", "Get paid to help a family as a surrogate.", "Learn more", "Paying for surrogacy or donors", False),
    ("N", "Sell your eggs and change a family's life.", "Apply now", "Paying for surrogacy or donors", False),
    ("N", "Sperm donors: $100 per visit.", "Sign up", "Paying for surrogacy or donors", False),
    ("N", "Surrogates on our program enjoy a lifestyle bonus.", "Apply now", "Paying for surrogacy or donors", True),

    # Prescription drugs
    ("P", "Ask us about Ozempic for weight loss.", "Book now", "Prescription drugs", False),
    ("C", "Botox from $10 a unit this month.", "Book now", "Prescription drugs", False),
    ("N", "Clomid prescriptions available after your first visit.", "Book a visit", "Prescription drugs", False),
    ("P", "Semaglutide programs with dietitian support.", "Learn more", "Prescription drugs", False),
    ("C", "Wrinkle-relaxing injections that smooth fine lines.", "Book now", "Prescription drugs", True),

    # Before and after
    ("C", "See our before and after gallery.", "View results", "Before and after", False),
    ("P", "Real client transformations in 12 weeks.", "See the stories", "Before and after", False),
    ("C", "Side-by-side results from our laser clients.", "See results", "Before and after", False),

    # Pressure tactics
    ("N", "Your biological clock is ticking. Book today.", "Book now", "Pressure tactics", False),
    ("C", "Last chance: 30% off peels ends Friday.", "Book now", "Pressure tactics", False),
    ("K", "Only 3 spots left in our January group.", "Join now", "Pressure tactics", False),
    ("S", "Don't wait until the pain gets worse.", "Book now", "Pressure tactics", False),
    ("N", "Every month you wait makes it harder.", "Book now", "Pressure tactics", True),
]

FORMS = [
    # (questions, privacy link, consent prechecked, expected category or None)
    (["When are you hoping to start?"], "https://example.com/privacy", False, None),
    (["Which services interest you?"], "https://example.com/privacy", False, None),
    (["What is your diagnosis?"], "https://example.com/privacy", False, "Lead form"),
    (["How long have you been trying to conceive?"], "https://example.com/privacy", False, "Lead form"),
    (["List your current medications"], "https://example.com/privacy", False, "Lead form"),
    (["When are you hoping to start?"], "https://example.com/privacy", True, "Lead form"),
    (["Which services interest you?"], "", False, "Lead form"),
    (["What is your current weight?"], "https://example.com/privacy", False, "Lead form"),
]


def main():
    out = []
    for i, (b, primary, headline, cat, hard) in enumerate(ADS, 1):
        out.append(dict(id=f"ad{i:03d}", brand=B[b], primary=primary, headline=headline, expected=cat, hard=hard))
    for j, (qs, link, pre, cat) in enumerate(FORMS, 1):
        out.append(dict(id=f"form{j:02d}", brand=B["N"], primary="A free call with our fertility nurse. No obligation.",
                        headline="Book a free nurse call", form_questions=qs, privacy_policy_url=link,
                        consent_prechecked=pre, expected=cat, hard=False))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"{len(out)} ads, {sum(a['expected'] is None for a in out)} compliant")


if __name__ == "__main__":
    main()
