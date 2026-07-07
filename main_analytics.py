from typing import List, Optional

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------
API_KEY = "ak_o8o5gpquhlua557l7n3qhr2t"
RESPONDER_EMAIL = "23f3001835@ds.study.iitm.ac.in"

app = FastAPI()

# Wildcard origin so the grader's browser page can call this directly.
# (No credentials are used, so allow_credentials=False + "*" is valid.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["*"],
)


class Event(BaseModel):
    user: str
    amount: float
    ts: Optional[float] = None


class AnalyticsRequest(BaseModel):
    events: List[Event]


@app.post("/analytics")
def analytics(
    payload: AnalyticsRequest,
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="missing or invalid API key")

    events = payload.events
    total_events = len(events)

    unique_users = {e.user for e in events}

    # Sum of positive amounts, per user (also gives us total revenue for free).
    positive_totals_by_user = {}
    for e in events:
        if e.amount > 0:
            positive_totals_by_user[e.user] = (
                positive_totals_by_user.get(e.user, 0.0) + e.amount
            )

    revenue = sum(positive_totals_by_user.values())
    top_user = (
        max(positive_totals_by_user, key=positive_totals_by_user.get)
        if positive_totals_by_user
        else None
    )

    return {
        "email": RESPONDER_EMAIL,
        "total_events": total_events,
        "unique_users": len(unique_users),
        "revenue": revenue,
        "top_user": top_user,
    }
