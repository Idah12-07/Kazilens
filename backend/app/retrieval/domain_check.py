"""Look up when a website domain was registered (public RDAP data). Informational only."""
import re
from datetime import datetime, timezone
import httpx

DOMAIN = re.compile(r"(?i)\b((?:[a-z0-9-]+\.)+(?:co\.ke|or\.ke|com|net|org|info|biz|online|site|xyz|top|app|io|ke|co))\b")
IGNORE = {"google.com", "whatsapp.com", "facebook.com", "instagram.com", "tiktok.com", "youtube.com", "telegram.org", "gmail.com", "x.com"}


def find_domains(text: str, limit: int = 3) -> list[str]:
    found = []
    for m in DOMAIN.findall(text):
        d = m.lower().removeprefix("www.")
        if d not in IGNORE and d not in found:
            found.append(d)
    return found[:limit]


def registration_date(rdap: dict) -> datetime | None:
    for event in rdap.get("events", []):
        if event.get("eventAction") == "registration":
            try:
                return datetime.fromisoformat(event["eventDate"].replace("Z", "+00:00"))
            except (KeyError, ValueError):
                return None
    return None


async def check_domains(text: str) -> list[dict]:
    checks = []
    async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
        for domain in find_domains(text):
            try:
                response = await client.get(f"https://rdap.org/domain/{domain}")
                response.raise_for_status()
                date = registration_date(response.json())
            except (httpx.HTTPError, ValueError):
                continue
            if date:
                checks.append({"domain": domain, "registered": date.date().isoformat(), "age_days": (datetime.now(timezone.utc) - date).days})
    return checks
