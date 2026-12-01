import os
import json
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

JUDGE_PROMPT = """You are evaluating the output of an AI agent step.

Task input: {input}
Task output: {output}

Judge the output on these criteria:
1. Relevance: Does the output actually address the input?
2. Correctness: Is the output factually reasonable given the input?
3. Completeness: Is anything obviously missing?

Respond ONLY with valid JSON in this exact format, no other text, no markdown formatting:
{{"relevance_score": <1-5>, "correctness_score": <1-5>, "completeness_score": <1-5>, "reasoning": "<one short sentence>"}}
"""


def judge_span(span_dict):
    """
    Calls Gemini to judge a single span's input/output quality.
    Returns a dict with scores and reasoning, or an error dict if it fails.
    """
    try:
        prompt = JUDGE_PROMPT.format(
            input=json.dumps(span_dict.get("input")),
            output=json.dumps(span_dict.get("output")),
        )

        response = client.models.generate_content(
            model="gemini-flash-latest",
            contents=prompt,
        )

        raw_text = response.text.strip()

        # Gemini sometimes wraps JSON in markdown code fences - strip those if present
        if raw_text.startswith("```"):
            raw_text = raw_text.strip("`")
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
            raw_text = raw_text.strip()

        result = json.loads(raw_text)
        return result

    except Exception as e:
        return {"error": str(e)}