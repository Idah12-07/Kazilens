"""Small local retrieval over curated guidance: stopword-filtered, IDF-weighted keyword match."""
import json
import math
import re
from collections import Counter
from app.config import KNOWLEDGE_DIR

STOP = set("the and for you are with this that from your have not but can all any will was has had its our they them then than into over out who what when how why which about more most some such only also just very been being their there these those would could should may might must job jobs work offer opportunity online".split())


def _tokens(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{3,}", text.lower()) if w not in STOP}


def retrieve_guidance(query: str, limit: int = 4) -> list[dict]:
    try:
        docs = json.loads((KNOWLEDGE_DIR / "sources.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    terms = _tokens(query)
    doc_terms = [_tokens(f"{d.get('title', '')} {d.get('content', '')}") for d in docs]
    df = Counter(t for ts in doc_terms for t in ts)
    scored = []
    for doc, ts in zip(docs, doc_terms):
        score = sum(math.log(1 + len(docs) / df[t]) for t in terms & ts)
        if score >= 1.0:
            scored.append((score, doc))
    scored.sort(key=lambda x: x[0], reverse=True)
    pinned = [d for d in docs if d.get('pin')]
    matched = [d for _, d in scored if not d.get('pin')]
    return (pinned + matched)[:limit]
