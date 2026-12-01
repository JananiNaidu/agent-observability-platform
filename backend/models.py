from sqlalchemy import Column, String, Float, Text
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class SpanModel(Base):
    __tablename__ = "spans"

    span_id = Column(String, primary_key=True)
    trace_id = Column(String, index=True)
    parent_span_id = Column(String, nullable=True)
    name = Column(String)
    start_time = Column(Float)
    end_time = Column(Float, nullable=True)
    input = Column(Text, nullable=True)       # stored as JSON string
    output = Column(Text, nullable=True)      # stored as JSON string
    metadata_json = Column(Text, nullable=True)  # stored as JSON string
    status = Column(String, default="running")
    error_message = Column(Text, nullable=True)
class EvalResultModel(Base):
    __tablename__ = "eval_results"

    id = Column(String, primary_key=True)  # composite: span_id + check name
    span_id = Column(String, index=True)
    check = Column(String)
    passed = Column(String)  # storing "true"/"false" as string for simplicity
    detail = Column(Text, nullable=True)