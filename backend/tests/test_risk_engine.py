from app.models import AssessmentRequest as R
from app.risk_engine import assess_opportunity as run


def test_no_answers_never_claims_safe():
    r = run(R())
    assert r.band == "caution" and r.label == "Not enough information" and len(r.unknowns) == 9


def test_pay_to_withdraw_stops_on_its_own():
    assert run(R(withdrawal_fee="yes")).band == "stop_verify"


def test_fee_plus_guaranteed_earnings_stops():
    assert run(R(upfront_fee="yes", guaranteed_earnings="yes")).band == "stop_verify"


def test_upfront_fee_alone_is_caution():
    r = run(R(upfront_fee="yes"))
    assert r.band == "caution" and r.score == 25


def test_pay_to_join_referral_and_high_threshold_stops():
    r = run(R(upfront_fee="yes", recruitment_required="yes", high_withdrawal_threshold="yes"))
    assert r.band == "stop_verify" and r.score == 60


def test_credentials_are_critical():
    r = run(R(asks_for_credentials="yes"))
    assert r.band == "stop_verify" and r.indicators[0].severity == "critical"


def test_all_clear_is_not_a_guarantee():
    answers = {k: "no" for k in ["upfront_fee", "withdrawal_fee", "deposit_tiers", "high_withdrawal_threshold", "recruitment_required",
                                 "guaranteed_earnings", "withdrawal_terms_unclear", "asks_for_credentials"]}
    r = run(R(**answers, organisation_verifiable="yes"))
    assert r.band == "no_major_warning" and "not proof" in r.summary
