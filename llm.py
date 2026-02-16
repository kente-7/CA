"""
LLM Microservice

Flask microservice that provides an interface to the Mistral LLM API.
Listens on port 3000.

Endpoints:
    POST /llm - Send a prompt to the LLM and receive a response.
"""
import os
import requests
from flask import Flask, request

MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY", "")
MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"

app = Flask(__name__)

@app.route("/llm", methods=["POST"])
def endpoint():
  """
  Handle POST requests to /llm endpoint.

  Expects JSON body with 'prompt' field containing a non-empty string.

  Returns:
      200: {"output": response} - Success
      400: {} - Invalid input (missing/invalid prompt)
      500: {} - Mistral API error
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
  Send prompt to Mistral API and return the response.

  Args:
      prompt: The user's prompt string.

  Returns:
      str: The LLM response content, or None if the API call fails.
  """
  hdrs = {
    "Content-Type": "application/json",
    "Authorization": f"Bearer {MISTRAL_API_KEY}"
  }
  payload = {
    "model": "mistral-small-latest",
    "messages": [
      {"role": "user", "content": prompt}
    ]
  }
  rsp = requests.post(MISTRAL_API_URL, json=payload, headers=hdrs)
  if rsp.status_code == 200:
    return rsp.json()["choices"][0]["message"]["content"]
  else:
    return None

if __name__ == "__main__":
  app.run(host="localhost", port=3000)
