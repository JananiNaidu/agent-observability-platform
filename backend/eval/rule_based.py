def evaluate_span(span_dict):
    """
    Runs simple rule-based checks on a single span.
    Returns a list of evaluation results, e.g.:
    [{"check": "no_error", "passed": True}, ...]
    """
    results = []

    # Check 1: Did the span fail?
    results.append({
        "check": "no_error",
        "passed": span_dict.get("status") != "error",
        "detail": span_dict.get("error_message"),
    })

    # Check 2: Is the output empty or missing?
    output = span_dict.get("output")
    has_output = output is not None and output != {} and output != ""
    results.append({
        "check": "has_output",
        "passed": has_output,
        "detail": None if has_output else "Output was empty or missing",
    })

    # Check 3: Did it take too long? (threshold: 5 seconds)
    start = span_dict.get("start_time")
    end = span_dict.get("end_time")
    duration = (end - start) if (start and end) else None
    latency_ok = duration is not None and duration <= 5.0
    results.append({
        "check": "latency_under_5s",
        "passed": latency_ok,
        "detail": f"Took {duration:.2f}s" if duration is not None else "Missing timing data",
    })

    return results