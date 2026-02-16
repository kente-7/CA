"""
Auberge Microservice

Flask microservice that provides a guarded LLM interface.
Sanitizes both input prompts and output responses using guardrails.
Listens on port 3002.

Endpoints:
    POST /auberge - Send a prompt through the guarded LLM.
"""
import re
import requests
from flask import Flask, request

llm = "http://localhost:3000/llm"
guardrails = "http://localhost:3001/guardrails"

app = Flask(__name__)

@app.route("/auberge", methods=["POST"])
def endpoint():
  """
  Handle POST requests to /auberge endpoint.

  Expects JSON body with 'prompt' field containing a non-empty string.
  Sanitizes the prompt using guardrails, sends to LLM, then sanitizes the output.

  Returns:
      200: {"output": response} - Success (sanitized response)
      400: {} - Invalid input (missing/invalid prompt)
      500: {} - LLM or guardrails service error
  """
  js = request.get_json()
  prompt = js.get("prompt")
  if type(prompt) == str and len(prompt.strip()) > 0:
    output = work(prompt)
    if output != None:
      return {"output": output}, 200
    else:
      return {}, 500
  else:
    return {}, 400

def work(prompt):
  """
  Process a prompt through the guarded LLM pipeline.

  1. Fetch all guardrails from the Guardrails service.
  2. Sanitize the input prompt using the guardrails.
  3. Send the sanitized prompt to the LLM service.
  4. Sanitize the LLM output using the guardrails.

  Args:
      prompt: The user's prompt string.

  Returns:
      str: The sanitized LLM response, or None if an error occurs.
  """
  gs = fetch_guardrails()
  sanitized_prompt = apply(prompt, gs)
  llm_output = call_llm(sanitized_prompt)
  if llm_output != None:
    sanitized_output = apply(llm_output, gs)
    return sanitized_output
  else:
    return None

def fetch_guardrails():
  """
  Fetch all guardrails from the Guardrails service.

  Returns:
      list: List of guardrail dictionaries, or empty list if none/error.
  """
  rsp = requests.get(guardrails)
  if rsp.status_code == 200:
    ids = rsp.json()
    if ids:
      result = []
      for id in ids:
        r = requests.get(f"{guardrails}/{id}")
        if r.status_code == 200:
          result.append(r.json())
      return result
  return []

def apply(text, gs):
  """
  Apply all guardrails to a text string.

  Each guardrail's regex pattern is used to find matches in the text,
  which are replaced with the guardrail's substitution string.

  Args:
      text: The text to sanitize.
      gs: List of guardrail dictionaries with 'regx' and 'sub' fields.

  Returns:
      str: The sanitized text.
  """
  result = text
  for g in gs:
    try:
      pattern = g.get("regx", "")
      sub = g.get("sub", "")
      result = re.sub(pattern, sub, result)
    except re.error:
      continue
  return result

def call_llm(prompt):
  """
  Send a prompt to the LLM service.

  Args:
      prompt: The prompt string to send.

  Returns:
      str: The LLM response output, or None if the call fails.
  """
  rsp = requests.post(llm, json={"prompt": prompt})
  if rsp.status_code == 200:
    return rsp.json().get("output", "")
  else:
    return None

if __name__ == "__main__":
  app.run(host="localhost", port=3002)
