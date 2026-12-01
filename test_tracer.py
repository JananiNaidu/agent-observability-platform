from sdk.tracer import tracer
import time
import json

# Simulate a full pipeline run with nested agent calls
with tracer.start_span("pipeline_run") as root:
    root.set_input({"query": "What is the capital of France?"})

    with tracer.start_span("planner_agent") as planner:
        planner.set_input({"task": "identify capital city"})
        time.sleep(0.2)
        planner.set_output({"result": "Paris"})

    with tracer.start_span("responder_agent") as responder:
        responder.set_input({"result": "Paris"})
        time.sleep(0.1)
        responder.set_output({"final_answer": "The capital of France is Paris."})

    root.set_output({"answer": "The capital of France is Paris."})

# Print all finished spans, nicely formatted
print(json.dumps(tracer.finished_spans, indent=2))