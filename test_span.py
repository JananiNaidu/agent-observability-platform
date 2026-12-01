from sdk.span import Span
import time

# Simulate a root span (e.g. the overall pipeline run)
root_span = Span(name="pipeline_run")
root_span.set_input({"query": "What is the capital of France?"})

time.sleep(0.5)  # pretend some work happens

root_span.set_output({"answer": "Paris"})
root_span.set_metadata("model", "claude-sonnet-4-6")
root_span.end(status="success")

# Simulate a child span (e.g. one agent step inside the pipeline)
child_span = Span(
    name="planner_agent",
    parent_span_id=root_span.span_id,
    trace_id=root_span.trace_id
)
child_span.set_input({"task": "identify capital city"})
child_span.set_output({"result": "Paris"})
child_span.end(status="success")

# Print both spans as dictionaries
print("ROOT SPAN:")
print(root_span.to_dict())
print("\nCHILD SPAN:")
print(child_span.to_dict())