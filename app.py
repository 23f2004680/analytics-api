from collections import defaultdict
import time
import uuid
from typing import List

from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.middleware.base import BaseHTTPMiddleware

app = FastAPI()

EMAIL = "23f2004680@ds.study.iitm.ac.in"

API_KEY = "ak_9r6hs2w3xk8nlp8p9jvevr8t"

# CORS for this assignment
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MetricsMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        start = time.perf_counter()

        response = await call_next(request)

        response.headers["X-Request-ID"] = str(uuid.uuid4())
        response.headers["X-Process-Time"] = f"{time.perf_counter()-start:.6f}"

        return response


app.add_middleware(MetricsMiddleware)


class Event(BaseModel):
    user: str
    amount: float
    ts: int


class AnalyticsRequest(BaseModel):
    events: List[Event]


@app.post("/analytics")
async def analytics(
    request: AnalyticsRequest,
    x_api_key: str | None = Header(default=None)
):

    if x_api_key != API_KEY:
        return JSONResponse(
            status_code=401,
            content={"detail": "Unauthorized"}
        )

    total_events = len(request.events)

    unique_users = len(set(e.user for e in request.events))

    revenue = 0.0

    totals = defaultdict(float)

    for e in request.events:

        if e.amount > 0:
            revenue += e.amount
            totals[e.user] += e.amount

    top_user = ""

    if totals:
        top_user = max(totals, key=totals.get)

    return {
        "email": EMAIL,
        "total_events": total_events,
        "unique_users": unique_users,
        "revenue": revenue,
        "top_user": top_user,
    }