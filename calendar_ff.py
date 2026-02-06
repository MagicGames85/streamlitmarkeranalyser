from __future__ import annotations
from typing import List
import requests
from datetime import datetime

API_KEY = "SBNHud5hz5WgXsBhGEPJi4tJlZDQ6nRU"

def get_high_impact_usd_events() -> List[str]:
    """
    FMP economic_calendar filtered to today's US Medium/High events.
    Returns List[str] (compatible scoring.py).
    """
    today = datetime.utcnow().date().isoformat()

    url = "https://financialmodelingprep.com/api/v3/economic_calendar"
    params = {
        "apikey": API_KEY,
        "from": today,
        "to": today,
    }

    try:
        r = requests.get(url, params=params, timeout=12)
        if r.status_code != 200:
            return []

        data = r.json()
        events: List[str] = []

        for e in data:
            if e.get("country") != "US":
                continue

            impact = e.get("impact", "")
            if impact not in ("Medium", "High"):
                continue

            date_str = e.get("date", "")
            title = e.get("event", "")
            if not date_str or not title:
                continue

            events.append(f"{date_str} — {title} ({impact})")

        # dedupe
        seen = set()
        out = []
        for x in events:
            if x not in seen:
                out.append(x)
                seen.add(x)
        return out

    except Exception:
        return []
