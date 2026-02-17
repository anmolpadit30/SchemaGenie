import requests
import json
import re

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "gemma3:4b"   # or llama2, codellama, etc.

def parse_llm_json(text):
    # Remove markdown fences
    text = re.sub(r"```json", "", text)
    text = re.sub(r"```", "", text)

    # Extract JSON array
    match = re.search(r"\[.*\]", text, re.DOTALL)

    if not match:
        raise ValueError("No valid JSON found in LLM output")

    return json.loads(match.group(0))


def map_headers_with_llm(required_header_list, input_header_list):
    """
    Maps input headers to required headers using LLaMA LLM.
    Returns mapping in sequence of required headers.
    """

    prompt = f"""
    You are a data mapping assistant.

    Task:
    Map the INPUT headers to the REQUIRED headers using semantic meaning.

    Rules:
    - Match based on meaning, not exact words.
    - Return output ONLY in JSON array format.
    - follow the order of required headers in the output. If no match found for a required header, set input as null
    - If no match found, set input as null.
    - Return ONLY valid JSON array.
    - No markdown fences.
    - No explanation.

    REQUIRED HEADERS:
    {required_header_list}

    INPUT HEADERS:
    {input_header_list}

    Return format:
    [
      {{
        "mapping": "header from required list",
        "input": "header from input list"
      }}
    ]
    """

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL_NAME,
            "prompt": prompt,
            "stream": False
        }
    )
    # print("\nLLM Response Status:", response.json())  # Debug: Print full response for troubleshooting
    result_text = response.json()["response"]

    # Extract JSON safely
    try:
        mapping_json = parse_llm_json(result_text)
    except ValueError as e:
        raise ValueError("LLM did not return valid JSON:\n" + str(e))

    return mapping_json
