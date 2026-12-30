import os
import time

from collections import deque
from contextlib import contextmanager
from threading import Lock

from fastapi import APIRouter, HTTPException

from app.models.schemas import (
    AnalyzeRequest,
    AnalysisResponse
)

from app.services.analysis_service import AnalysisService
from app.services.ai_service import AIServiceError


router = APIRouter(
    prefix="/api",
    tags=["Project Analysis"]
)


class DemoGuard:

    def __init__(
        self,
        per_minute=6,
        per_day=60
    ):

        self.per_minute = per_minute
        self.per_day = per_day

        self.lock = Lock()
        self.requests = deque()
        self.active = False

    @contextmanager
    def reserve(self):

        with self.lock:

            now = time.monotonic()

            while (
                self.requests
                and now - self.requests[0] >= 86400
            ):
                self.requests.popleft()

            recent_requests = sum(
                now - timestamp < 60
                for timestamp in self.requests
            )

            if self.active:

                raise HTTPException(
                    status_code=429,
                    detail=(
                        "Another analysis is in progress. "
                        "Please try again shortly."
                    ),
                    headers={"Retry-After": "5"}
                )

            if recent_requests >= self.per_minute:

                raise HTTPException(
                    status_code=429,
                    detail=(
                        "Analysis rate limit reached. "
                        "Please try again in one minute."
                    ),
                    headers={"Retry-After": "60"}
                )

            if len(self.requests) >= self.per_day:

                raise HTTPException(
                    status_code=429,
                    detail=(
                        "The public demo usage limit has "
                        "been reached. Please try again later."
                    )
                )

            self.requests.append(now)
            self.active = True

        try:

            yield

        finally:

            with self.lock:

                self.active = False


demo_guard = DemoGuard()


def run_analysis(payload: AnalyzeRequest):

    try:

        service = AnalysisService()

        return service.analyze(
            payload.request_text
        )

    except AIServiceError:

        raise HTTPException(
            status_code=503,
            detail=(
                "The AI analysis service is unavailable "
                "or returned an invalid response. "
                "Please try again later."
            )
        ) from None


@router.post(
    "/analyze",
    response_model=AnalysisResponse
)
def analyze_project(payload: AnalyzeRequest):

    public_demo = (
        os.getenv("PUBLIC_DEMO", "0") == "1"
    )

    if public_demo:

        with demo_guard.reserve():

            return run_analysis(payload)

    return run_analysis(payload)