"""Run: python -m pytest tests"""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from adcheck import check, verdict


def cats(text, **kw):
    return {f["category"] for f in check(dict(primary=text, **kw))}


def test_viewer_condition_is_flagged():
    assert "Personal attributes" in cats("Do you suffer from chronic back pain?")


def test_describing_the_service_passes():
    assert not cats("Physiotherapy for runners and weekend athletes. Book online.")


def test_surrogacy_payment_is_a_reject():
    f = check(dict(primary="Become a surrogate and earn $40,000."))
    assert verdict(f) == "Reject" and f[0]["rule"] == "AH1"


def test_prechecked_consent_is_a_reject():
    assert verdict(check(dict(primary="Book a call.", consent_prechecked=True))) == "Reject"


def test_health_question_in_form():
    assert "Lead form" in cats("Book a call.", form_questions=["What is your diagnosis?"], privacy_policy_url="x")


def test_no_false_alarms_on_compliant_test_ads():
    ads = json.loads((ROOT / "data" / "test_ads.json").read_text())
    assert all(not check(a) for a in ads if a["expected"] is None)


def test_cli_strict_mode_fails_a_bad_ad():
    r = subprocess.run([sys.executable, "-m", "adcheck", "examples/ads.json", "--strict"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 1 and "REJECT" in r.stdout and "PASS" in r.stdout
