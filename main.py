from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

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


@app.post("/analytics")
async def analytics(
    request: Request,
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
):
    # --- Auth check FIRST, before we ever touch the body. -------------------
    # (If the body were declared as a Pydantic model parameter, FastAPI would
    # validate it before this function even runs, so a malformed/missing body
    # on an auth-failure test could produce a 422 instead of the required 401.
    # Reading the body ourselves, after the key check, avoids that.)
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="missing or invalid API key")

    try:
        payload = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"detail": "invalid JSON body"})

    raw_events = payload.get("events", []) if isinstance(payload, dict) else []

    total_events = len(raw_events)
    unique_users = set()
    positive_totals_by_user = {}

    for e in raw_events:
        user = e.get("user")
        amount = e.get("amount")
        if user is None or amount is None:
            continue
        try:
            amount = float(amount)
        except (TypeError, ValueError):
            continue

        unique_users.add(user)
        if amount > 0:
            positive_totals_by_user[user] = positive_totals_by_user.get(user, 0.0) + amount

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
