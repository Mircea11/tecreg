"""Assess API: model proposals, human review and deterministic report."""

import logging
from pathlib import Path
from datetime import date

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from assessment_intake import (
    FACTS, CONTEXT, propose, live_model,
    confirmed_report
)

router = APIRouter()
ROOT = Path(__file__).resolve().parents[1]
logger = logging.getLogger(__name__)


class IntakeRequest(BaseModel):
    description: str = Field(min_length=1, max_length=8000)
    manual: bool = False


class ReportRequest(BaseModel):
    intake: dict
    as_of: str = Field(
        default_factory=lambda: date.today().isoformat()
    )


@router.get("/assess.html", include_in_schema=False)
def assess_page():
    return FileResponse(ROOT / "assess.html")


@router.get("/api/assess/schema")
def assessment_schema():
    fields = []

    for group, questions in (
        ("facts", FACTS), ("context", CONTEXT)
    ):
        for key, question in questions.items():
            kind = (
                "text" if key in {
                    "intended_purpose", "annex_iii_point"
                }
                else "date" if key.endswith("_date")
                else "boolean"
            )
            fields.append({
                "key": key,
                "group": group,
                "question": question,
                "type": kind
            })

    return {"fields": fields}


@router.post("/api/assess/intake")
def assessment_intake(body: IntakeRequest):
    try:
        if body.manual:
            result = propose(
                body.description,
                lambda *_: '{"proposals":[]}'
            )
            result["extraction_diagnostics"]["status"] = (
                "manual_review"
            )
            return result

        return propose(body.description, live_model)

    except ValueError as exc:
        raise HTTPException(
            status_code=422, detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Assess extraction unavailable")
        raise HTTPException(
            status_code=503,
            detail="Extraction unavailable. Use manual review."
        ) from exc


@router.post("/api/assess/report")
def assessment_report(body: ReportRequest):
    try:
        return confirmed_report(body.intake, body.as_of)

    except (ValueError, KeyError, TypeError) as exc:
        raise HTTPException(
            status_code=422, detail=str(exc)
        ) from exc
