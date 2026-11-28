from app.privacy import redact
from app.retrieval.knowledge import retrieve_guidance


def test_redacts_phone_email_code_and_long_numbers():
    out = redact("Call 0712 345 678 or a@b.co, OTP 482913, id 12345678")
    assert "0712" not in out and "a@b.co" not in out and "482913" not in out and "12345678" not in out


def test_keeps_words_needed_for_analysis():
    assert "password" in redact("They asked for my password to withdraw")


def test_stopword_only_query_returns_only_pinned_guidance():
    assert all(d.get("pin") for d in retrieve_guidance("the and for you are with this"))


def test_relevant_query_returns_guidance():
    assert retrieve_guidance("recruiter asked for my passwords and data protection details")


def test_pinned_guidance_always_included():
    ids = {d["id"] for d in retrieve_guidance("completely unrelated text")}
    assert {"brs-company-search", "ke-cirt-report", "odpc-data-protection"} <= ids


def test_agency_query_adds_nea():
    assert "nea-agency-licence" in {d["id"] for d in retrieve_guidance("recruitment agency job abroad licensed", limit=6)}


def test_web_signal_counts_only_warnings_about_the_name():
    from app.retrieval.web_search import web_signal
    rs = [{"title": "Acme Tasks scam warning", "content": ""}, {"title": "Acme Tasks careers", "content": "hiring"}, {"title": "Other firm fraud", "content": ""}]
    assert web_signal(rs, "Acme Tasks") == {"results": 3, "mentions_warnings": 1}


def test_domain_finding_and_date_parsing():
    from app.retrieval.domain_check import find_domains, registration_date
    assert find_domains("Visit www.fastpay-tasks.com or whatsapp.com now") == ["fastpay-tasks.com"]
    assert registration_date({"events": [{"eventAction": "registration", "eventDate": "2026-11-01T00:00:00Z"}]}).year == 2026
