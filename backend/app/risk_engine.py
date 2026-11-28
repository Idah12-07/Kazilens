from .models import AssessmentRequest, AssessmentResponse, Indicator

DISCLAIMER = ("This is a preliminary check based on the answers you gave. It cannot prove that an offer is "
              "genuine or fraudulent. Verify independently before you pay or share information.")

# (key, points, title, explanation, serious enough to stop on its own)
RULES = [
    ("withdrawal_fee", 30, "You must pay to withdraw your earnings", "Paying to release money you already earned is the most common sign of a task-platform scam. Do not send more money.", True),
    ("upfront_fee", 25, "You must pay to join or start", "Fees to access work, including registration, activation or subscription fees, are a major warning sign.", False),
    ("deposit_tiers", 15, "You must pay more to unlock higher earnings", "Upgrade or VIP tiers that ask for deposits are a common way to take more money after the first payment.", False),
    ("recruitment_required", 20, "Earnings depend on recruiting people", "If you earn mainly by bringing in others, the scheme may be built on recruitment rather than real work.", False),
    ("guaranteed_earnings", 15, "High or guaranteed earnings are promised", "Guaranteed returns for simple tasks are rarely honest. Ask for written, realistic pay terms.", False),
    ("high_withdrawal_threshold", 15, "The minimum withdrawal is very high", "A high payout threshold can keep you working or paying without ever receiving money.", False),
    ("withdrawal_terms_unclear", 10, "Payment or withdrawal terms are unclear", "If you cannot tell when and how you will be paid, you cannot know whether you will be.", False),
]
UNKNOWN_LABELS = {
    "upfront_fee": "Whether you must pay to join", "withdrawal_fee": "Whether you must pay to withdraw",
    "deposit_tiers": "Whether higher earnings require more payments", "high_withdrawal_threshold": "How high the minimum withdrawal is",
    "recruitment_required": "Whether earning depends on recruiting", "guaranteed_earnings": "Whether the promised earnings are realistic",
    "withdrawal_terms_unclear": "Whether the payment terms are clear", "organisation_verifiable": "Who is behind the offer",
    "asks_for_credentials": "Whether they ask for your password, PIN or OTP",
}


def assess_opportunity(p: AssessmentRequest) -> AssessmentResponse:
    score, indicators, unknowns, stop = 0, [], [], False
    for key, points, title, why, alone in RULES:
        answer = getattr(p, key)
        if answer == "yes":
            score += points
            stop = stop or alone
            indicators.append(Indicator(key=key, title=title, points=points, severity="high" if points >= 20 else "medium", explanation=why))
        elif answer == "unknown":
            unknowns.append(UNKNOWN_LABELS[key])
    if p.organisation_verifiable == "no":
        score += 15
        indicators.append(Indicator(key="organisation_verifiable", title="You have not verified who is behind it", points=15, severity="medium",
                                    explanation="A polished website or social page is not proof. Find the organisation through a source you found yourself."))
    elif p.organisation_verifiable == "unknown":
        unknowns.append(UNKNOWN_LABELS["organisation_verifiable"])
    if p.asks_for_credentials == "yes":
        indicators.append(Indicator(key="asks_for_credentials", title="They ask for your password, PIN or OTP", severity="critical",
                                    explanation="No genuine employer or platform needs these. Stop, and secure any account you have shared."))
    elif p.asks_for_credentials == "unknown":
        unknowns.append(UNKNOWN_LABELS["asks_for_credentials"])

    score = min(score, 100)
    stop = stop or score >= 50 or (p.upfront_fee == "yes" and p.guaranteed_earnings == "yes") or any(i.severity == "critical" for i in indicators)
    if stop:
        band, label = "stop_verify", "Stop and verify"
        summary = "Serious warning signs. Do not pay or share personal details until you have verified this independently."
    elif score >= 20:
        band, label = "caution", "Be careful"
        summary = "There are warning signs to check before you commit money, time or personal details."
    elif unknowns:
        band, label = "caution", "Not enough information"
        summary = "We cannot tell yet. Find out the unanswered points below before you go further."
    else:
        band, label = "no_major_warning", "No red flags in your answers"
        summary = "Your answers did not trigger the main warning signs. That is not proof the offer is safe, so keep verifying."

    steps = ["Look up the organisation using contact details you found yourself, not links in the message.",
             "Get the pay terms, fees and withdrawal rules in writing before you start.",
             "Never pay to unlock earnings or share a password, PIN or OTP."]
    if p.asks_for_credentials == "yes":
        steps.insert(0, "Stop replying. If you shared a password or PIN, change it through the official service.")
    if p.upfront_fee == "yes" or p.withdrawal_fee == "yes":
        steps.insert(0, "Do not send the payment until you have verified the organisation and the reason for the fee.")
    return AssessmentResponse(score=score, band=band, label=label, summary=summary, indicators=indicators, unknowns=unknowns,
                              next_steps=list(dict.fromkeys(steps)), disclaimer=DISCLAIMER)
