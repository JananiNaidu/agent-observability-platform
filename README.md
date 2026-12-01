# AI Agent Observability Platform

An end-to-end observability platform for monitoring, tracing, and evaluating AI agent workflows. It provides hierarchical execution tracing, visual trace timelines, performance monitoring, and automated output evaluation using rule-based checks and an LLM-as-a-Judge.

## Overview

As AI applications become more complex, debugging multi-agent workflows becomes difficult. It is important to understand which agent executed, how long it took, what output it generated, and whether the result was successful.

This project addresses that challenge by providing a centralized observability system that captures agent execution details and makes them accessible through a visual dashboard.

## Key Features

- **Distributed Tracing:** Tracks execution across multiple agents using unique trace IDs and span IDs.
- **Hierarchical Spans:** Maintains parent-child relationships between pipeline and agent executions.
- **Visual Trace Dashboard:** Displays execution timelines and agent-level spans through a React dashboard.
- **Performance Monitoring:** Records execution duration and agent status.
- **Rule-Based Evaluation:** Checks for errors, missing outputs, and execution latency.
- **LLM-as-a-Judge:** Uses Gemini to evaluate agent outputs for relevance, correctness, and completeness.
- **Persistent Storage:** Stores trace and evaluation data using SQLite and SQLAlchemy.
- **Pipeline Integration:** Connects with a real multi-agent code generation pipeline.

## Architecture

```mermaid
flowchart TD
    A[Multi-Agent Code Pipeline] --> B[Observability SDK]
    B --> C[Trace and Span Exporter]
    C --> D[FastAPI Backend]
    D --> E[SQLite Database]
    D --> F[Rule-Based Evaluation]
    D --> G[LLM-as-a-Judge]
    E --> H[React Dashboard]
    F --> H
    G --> H
```

## Technology Stack

| Component         | Technology                    |
| ----------------- | ----------------------------- |
| Backend           | Python, FastAPI               |
| Frontend          | React, Vite, JavaScript       |
| Database          | SQLite, SQLAlchemy            |
| Tracing SDK       | Python                        |
| Evaluation        | Rule-based checks, Gemini LLM |
| API Communication | REST API                      |

## How It Works

1. The multi-agent pipeline starts an execution trace.
2. The observability SDK creates spans for individual agents.
3. Each span records inputs, outputs, metadata, timestamps, and execution status.
4. The exporter sends completed spans to the FastAPI backend.
5. The backend stores trace data in SQLite.
6. Rule-based evaluation checks execution results.
7. A background LLM evaluator assesses output quality.
8. The React dashboard displays traces, execution timelines, and evaluation results.

## Evaluation System

### Rule-Based Evaluation

The platform currently performs checks such as:

- `no_error` – Checks whether execution completed without errors.
- `has_output` – Checks whether an agent produced an output.
- `latency_under_5s` – Checks whether execution stayed below the configured latency threshold.

### LLM-as-a-Judge

A Gemini-based evaluator assesses agent outputs across three dimensions:

- Relevance
- Correctness
- Completeness

LLM evaluations run in the background so that trace ingestion does not have to wait for the quality assessment.

## API Endpoints

| Method | Endpoint | Purpose                     |
| ------ | -------- | --------------------------- |
| POST   | `/spans` | Ingest trace spans          |
| GET    | `/spans` | Retrieve stored spans       |
| GET    | `/evals` | Retrieve evaluation results |

FastAPI interactive documentation is available at `/docs` when the backend is running.

## Project Structure

```text
agent-observability-platform/
│
├── backend/
│   ├── eval/
│   │   ├── llm_judge.py
│   │   └── rule_based.py
│   ├── db.py
│   ├── main.py
│   └── models.py
│
├── dashboard/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── index.css
│   └── package.json
│
├── sdk/
│   ├── span.py
│   ├── tracer.py
│   └── exporter.py
│
├── test_judge.py
├── test_span.py
├── test_tracer.py
└── README.md
```

## Running Locally

### 1. Clone the repository

```bash
git clone https://github.com/JananiNaidu/agent-observability-platform.git
cd agent-observability-platform
```

### 2. Start the backend

Ensure the backend Python dependencies are installed and the required Gemini API key is configured locally.

```powershell
py -3.14 -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Backend: `http://127.0.0.1:8000`

API documentation: `http://127.0.0.1:8000/docs`

### 3. Start the dashboard

Open another terminal:

```powershell
cd dashboard
npm install
npm run dev
```

Dashboard: `http://localhost:5173`

### 4. Connect the multi-agent pipeline

The observability SDK can be integrated into an agent workflow to export execution spans to the backend.

The integrated pipeline project is available here:

[Multi-Agent Code Pipeline](https://github.com/JananiNaidu/multi-agent-code-pipeline)

## Current Implementation

- Python tracing SDK with automatic parent-child span relationships.
- FastAPI backend with SQLite persistence.
- React dashboard with visual trace timelines.
- Rule-based and LLM-based evaluation.
- Integration with a multi-agent code generation workflow.
- Local execution and trace visualization.

## Future Improvements

- PostgreSQL integration for production-scale persistence.
- API key authentication and access control.
- Rate limiting and batch span ingestion.
- Token usage and LLM cost tracking.
- Docker-based deployment.
- Cloud deployment and monitoring.

## Author

**V Janani&#x20;**

GitHub: [@JananiNaidu](https://github.com/JananiNaidu)

---

*Built to make AI agent workflows more transparent, measurable, and easier to debug.*
