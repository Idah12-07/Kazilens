import time
from collections import defaultdict, deque
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from .ai.gemini_service import explain_assessment, extract_signals
from .config import AI_ENABLED, ALLOWED_ORIGINS, GEMINI_API_KEY, GEMINI_MODEL, RATE_LIMIT_PER_MIN, TAVILY_API_KEY, WEB_ENABLED
from .models import SIGNALS, AssessmentRequest, AssessmentResponse
from .privacy import redact
from .retrieval.knowledge import retrieve_guidance
from .retrieval.domain_check import check_domains
from .retrieval.web_search import search_org
from .risk_engine import assess_opportunity

app = FastAPI(title="KaziLens API", version="1.0.0", description="Rules-first risk check for online jobs and earning offers.")
app.add_middleware(CORSMiddleware, allow_origins=ALLOWED_ORIGINS, allow_credentials=False, allow_methods=["GET", "POST"], allow_headers=["Content-Type"])
_hits: dict[str, deque] = defaultdict(deque)


def _rate_limited(ip: str) -> bool:
    now, q = time.time(), _hits[ip]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= RATE_LIMIT_PER_MIN:
        return True
    q.append(now)
    return False


@app.get("/api/health")
def health():
    return {"status": "ok", "version": app.version}


@app.get("/api/status")
def status():
    return {"llm": bool(AI_ENABLED and GEMINI_API_KEY), "live_search": bool(WEB_ENABLED and TAVILY_API_KEY), "local_retrieval": True, "model": GEMINI_MODEL if GEMINI_API_KEY else None}


@app.post("/api/assess", response_model=AssessmentResponse)
async def assess(payload: AssessmentRequest, request: Request):
    if _rate_limited(request.client.host if request.client else "unknown"):
        raise HTTPException(status_code=429, detail="Too many checks in a short time. Wait a minute and try again.")
    data = payload.model_dump()
    title, org, text = (redact(data[k]) for k in ("opportunity_title", "organisation", "description"))
    guidance = retrieve_guidance(f"{title} {org} {text}")
    extracted: dict = {}
    if AI_ENABLED and GEMINI_API_KEY and text.strip():
        try:
            extracted = extract_signals(title, org, text)
        except Exception:
            extracted = {}
        for key in SIGNALS:  # Only an explicit "yes" from the advert is accepted; silence never becomes "no".
            if data.get(key) == "unknown" and extracted.get(key) == "yes":
                data[key] = "yes"
    name = org or title
    web, signal = ([], {})
    if WEB_ENABLED and TAVILY_API_KEY and (name or extracted.get("search_query")):
        web, signal = await search_org(name, str(extracted.get("search_query") or ""))
    domains = await check_domains(text) if text.strip() else []

    result = assess_opportunity(AssessmentRequest(**data)).model_dump()
    facts = extracted.get("extracted_facts", [])
    result["extracted_facts"] = [str(f) for f in facts][:8] if isinstance(facts, list) else []
    result["web_evidence"] = web
    result["domain_checks"] = domains
    notes = []
    if signal.get("mentions_warnings"):
        notes.append(f"{signal['mentions_warnings']} of {signal['results']} search results mention scams or warnings. Open them to see if they are about the same organisation.")
    notes += [f"The website {d['domain']} was registered {d['age_days']} days ago. New sites are common in scams, but genuine ones can be new too." for d in domains if d["age_days"] < 180]
    result["notes"] = notes
    result["knowledge_sources"] = [{"title": g.get("title"), "url": g.get("url"), "summary": g.get("summary", ""), "use": g.get("use", "")} for g in guidance]
    result["feature_status"] = {"llm_used": bool(extracted), "live_search_used": bool(web), "local_retrieval_used": bool(guidance), "domain_check_used": bool(domains)}
    if AI_ENABLED and GEMINI_API_KEY:
        try:
            result["ai_explanation"] = explain_assessment(result, web, guidance)
        except Exception:
            result["ai_explanation"] = ""
    return result
