import time
from backend.eval.llm_judge import judge_span

fake_span = {
    "input": {"query": "What is the capital of France?"},
    "output": {"answer": "The capital of France is Paris."},
}

start = time.time()
result = judge_span(fake_span)
end = time.time()

print(result)
print(f"Took {end - start:.2f} seconds")