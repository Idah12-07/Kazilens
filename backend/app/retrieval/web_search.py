import asyncio
import re
import httpx
from app.config import TAVILY_API_KEY

WARN = re.compile(r"\b(scams?|scammers?|fraud|fraudulent|fake|ponzi|pyramid|beware|warning|warns?|unpaid|complaints?)\b", re.I)


async def _search(client: httpx.AsyncClient, query: str) -> list[dict]:
    payload = {"api_key": TAVILY_API_KEY, "query": query[:300], "search_depth": "basic", "max_results": 5, "include_answer": False}
    try:
        response = await client.post("https://api.tavily.com/search", json=payload)
        response.raise_for_status()
        return [{"title": x.get("title", "Untitled"), "url": x.get("url", ""), "content": (x.get("content") or "")[:600]} for x in response.json().get("results", [])]
    except (httpx.HTTPError, ValueError):
        return []


def web_signal(results: list[dict], name: str) -> dict:
    """Count results that mention warning words next to the organisation name. Informational only."""
    tokens = [w for w in re.findall(r"[a-z0-9]{4,}", name.lower())]
    hits = 0
    for r in results:
        text = f"{r.get('title', '')} {r.get('content', '')}"
        if WARN.search(text) and (not tokens or any(t in text.lower() for t in tokens)):
            hits += 1
    return {"results": len(results), "mentions_warnings": hits}


async def search_org(name: str, extra_query: str = "") -> tuple[list[dict], dict]:
    if not TAVILY_API_KEY:
        return [], {}
    first = extra_query.strip() or f"{name} reviews".strip()
    queries = list(dict.fromkeys(q for q in [first, f"{name} scam Kenya".strip() if name else ""] if q))
    async with httpx.AsyncClient(timeout=12.0) as client:
        batches = await asyncio.gather(*(_search(client, q) for q in queries))
    seen, results = set(), []
    for item in (r for batch in batches for r in batch):
        if item["url"] and item["url"] not in seen:
            seen.add(item["url"])
            results.append(item)
    return results[:8], web_signal(results, name)
