import json
from fastapi import FastAPI, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, Any
import uuid
from backend.models import SpanModel, EvalResultModel
from backend.eval.rule_based import evaluate_span
from backend.eval.llm_judge import judge_span

from backend.db import init_db, get_db, SessionLocal
from backend.models import SpanModel

app = FastAPI()
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create the database table on startup (if it doesn't exist yet)
init_db()


class SpanIn(BaseModel):
    trace_id: str
    span_id: str
    parent_span_id: Optional[str] = None
    name: str
    start_time: float
    end_time: Optional[float] = None
    input: Optional[Any] = None
    output: Optional[Any] = None
    metadata: Optional[dict] = {}
    status: str = "running"
    error_message: Optional[str] = None


@app.get("/")
def health_check():
    return {"status": "ok", "message": "Observability backend is running"}


@app.post("/spans")
def ingest_span(span: SpanIn, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    db_span = SpanModel(
        span_id=span.span_id,
        trace_id=span.trace_id,
        parent_span_id=span.parent_span_id,
        name=span.name,
        start_time=span.start_time,
        end_time=span.end_time,
        input=json.dumps(span.input),
        output=json.dumps(span.output),
        metadata_json=json.dumps(span.metadata),
        status=span.status,
        error_message=span.error_message,
    )
    db.merge(db_span)
    db.commit()

    # Run fast rule-based evals immediately (these are instant, no need to background them)
    eval_results = evaluate_span(span.dict())
    for result in eval_results:
        eval_row = EvalResultModel(
            id=f"{span.span_id}:{result['check']}",
            span_id=span.span_id,
            check=result["check"],
            passed=str(result["passed"]),
            detail=result["detail"],
        )
        db.merge(eval_row)
    db.commit()

    # Run the slow LLM judge in the background, AFTER responding to the SDK
    if span.output:
        background_tasks.add_task(run_llm_judge_and_save, span.span_id, span.dict())

    return {"received": True, "span_id": span.span_id}


def run_llm_judge_and_save(span_id, span_dict):
    """Runs in the background, after the HTTP response has already been sent."""
    db = SessionLocal()
    try:
        judge_result = judge_span(span_dict)
        if "error" not in judge_result:
            for score_name in ["relevance_score", "correctness_score", "completeness_score"]:
                if score_name in judge_result:
                    eval_row = EvalResultModel(
                        id=f"{span_id}:llm_{score_name}",
                        span_id=span_id,
                        check=f"llm_{score_name}",
                        passed=str(judge_result[score_name]),
                        detail=judge_result.get("reasoning"),
                    )
                    db.merge(eval_row)
        db.commit()
    finally:
        db.close()
@app.get("/spans")
def get_spans(db: Session = Depends(get_db)):
    spans = db.query(SpanModel).all()
    result = []
    for s in spans:
        result.append({
            "span_id": s.span_id,
            "trace_id": s.trace_id,
            "parent_span_id": s.parent_span_id,
            "name": s.name,
            "start_time": s.start_time,
            "end_time": s.end_time,
            "input": json.loads(s.input) if s.input else None,
            "output": json.loads(s.output) if s.output else None,
            "metadata": json.loads(s.metadata_json) if s.metadata_json else {},
            "status": s.status,
            "error_message": s.error_message,
        })
    return result
@app.get("/evals")
def get_evals(db: Session = Depends(get_db)):
    results = db.query(EvalResultModel).all()
    return [
        {
            "span_id": r.span_id,
            "check": r.check,
            "passed": r.passed,
            "detail": r.detail,
        }
        for r in results
    ]