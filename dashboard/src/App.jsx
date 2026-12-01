import { useEffect, useState } from "react";

function App() {
  const [spans, setSpans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [evals, setEvals] = useState([]);

  useEffect(() => {
    Promise.all([
      fetch("http://127.0.0.1:8000/spans").then((res) => {
        if (!res.ok) throw new Error("Failed to fetch spans");
        return res.json();
      }),
      fetch("http://127.0.0.1:8000/evals").then((res) => {
        if (!res.ok) throw new Error("Failed to fetch evals");
        return res.json();
      }),
    ])
      .then(([spansData, evalsData]) => {
        setSpans(spansData);
        setEvals(evalsData);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  if (loading) return <p>Loading traces...</p>;
  if (error) return <p>Error: {error}</p>;

  // Group spans by trace_id
  const traces = {};
  spans.forEach((span) => {
    if (!traces[span.trace_id]) {
      traces[span.trace_id] = [];
    }
    traces[span.trace_id].push(span);
  });

  return (
    <div style={{ padding: "20px", fontFamily: "sans-serif" }}>
      <h1>Agent Observability Dashboard</h1>
      <p>{Object.keys(traces).length} traces found ({spans.length} total spans)</p>

      {Object.entries(traces).map(([traceId, traceSpans]) => (
        <TraceCard key={traceId} traceId={traceId} spans={traceSpans} evals={evals} />
      ))}
    </div>
  );
}

function TraceCard({ traceId, spans, evals }) {
  // Find the root span (no parent) to calculate the total trace duration
  const rootSpan = spans.find((s) => !s.parent_span_id) || spans[0];
  const traceStart = rootSpan.start_time;
  const traceEnd = Math.max(...spans.map((s) => s.end_time || s.start_time));
  const totalDuration = traceEnd - traceStart || 1; // avoid divide-by-zero

  // Build a map: parent_span_id -> [children]
  const childrenMap = {};
  spans.forEach((span) => {
    const key = span.parent_span_id || "root";
    if (!childrenMap[key]) childrenMap[key] = [];
    childrenMap[key].push(span);
  });

  function getSpanEvals(spanId) {
    const spanEvals = evals.filter((e) => e.span_id === spanId);
    const llmScores = spanEvals.filter((e) => e.check.startsWith("llm_"));
    const ruleChecks = spanEvals.filter((e) => !e.check.startsWith("llm_"));
    const ruleFailed = ruleChecks.some((e) => e.passed === "False");
    return { llmScores, ruleFailed };
  }

  function scoreColor(score) {
    const n = parseInt(score, 10);
    if (n >= 4) return "#4caf50";
    if (n === 3) return "#ff9800";
    return "#f44336";
  }

  function renderSpan(span, depth) {
    const offsetPct = ((span.start_time - traceStart) / totalDuration) * 100;
    const widthPct = (((span.end_time || span.start_time) - span.start_time) / totalDuration) * 100;
    const children = childrenMap[span.span_id] || [];
    const { llmScores, ruleFailed } = getSpanEvals(span.span_id);

    return (
      <div key={span.span_id} style={{ marginLeft: depth * 20, marginBottom: "8px" }}>
        <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
          <div style={{ width: "180px", fontSize: "14px" }}>
            <strong>{span.name}</strong>
            <div style={{ fontSize: "11px", color: span.status === "error" ? "red" : "#666" }}>
              {span.status}
              {ruleFailed && <span style={{ color: "red" }}> ⚠ check failed</span>}
            </div>
          </div>
          <div style={{ flex: 1, background: "#eee", height: "18px", position: "relative", borderRadius: "4px" }}>
            <div
              style={{
                position: "absolute",
                left: `${offsetPct}%`,
                width: `${Math.max(widthPct, 1)}%`,
                background: span.status === "error" ? "#e57373" : "#64b5f6",
                height: "100%",
                borderRadius: "4px",
              }}
            />
          </div>
          <div style={{ fontSize: "12px", color: "#666", width: "70px" }}>
            {((span.end_time || span.start_time) - span.start_time).toFixed(2)}s
          </div>
        </div>

        {llmScores.length > 0 && (
          <div style={{ display: "flex", gap: "6px", marginTop: "4px", marginLeft: "0px" }}>
            {llmScores.map((e) => (
              <span
                key={e.check}
                title={e.detail || ""}
                style={{
                  fontSize: "11px",
                  padding: "2px 8px",
                  borderRadius: "10px",
                  background: scoreColor(e.passed),
                  color: "white",
                }}
              >
                {e.check.replace("llm_", "").replace("_score", "")}: {e.passed}/5
              </span>
            ))}
          </div>
        )}

        {children.map((child) => renderSpan(child, depth + 1))}
      </div>
    );
  }

  return (
    <div
      style={{
        border: "1px solid #ccc",
        borderRadius: "8px",
        padding: "16px",
        marginBottom: "20px",
      }}
    >
      <h3>Trace: {traceId.slice(0, 8)}...</h3>
      <p style={{ fontSize: "12px", color: "#888" }}>Total duration: {totalDuration.toFixed(2)}s</p>
      {renderSpan(rootSpan, 0)}
    </div>
  );
}

export default App;