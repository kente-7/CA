"""
Guardrails Microservice

Flask microservice that provides CRUD operations for regex-based guardrails.
Stores guardrails in Firebase Realtime Database. Listens on port 3001.

Endpoints:
    PUT /guardrails/<id> - Create or update a guardrail.
    GET /guardrails/<id> - Read a guardrail by ID.
    GET /guardrails - List all guardrail IDs.
    DELETE /guardrails/<id> - Delete a guardrail.
"""
import database
import re
from flask import Flask, request

app = Flask(__name__)

@app.route("/guardrails/<string:id>", methods=["PUT"])
def create_guardrail(id):
  """
  Create or update a guardrail.

  Expects JSON body with 'id', 'regx' (regex pattern), and 'sub' (substitution string).
  The URL id must match the body id.

  Returns:
      201: {} - Created (new guardrail)
      204: {} - Updated (existing guardrail)
      400: {} - Invalid input (missing fields, type errors, invalid regex, ID mismatch)
      500: {} - Database error
  """
  js = request.get_json()
  id2 = js.get("id")
  regx = js.get("regx")
  sub = js.get("sub")
  if type(id2) == str and type(regx) == str and type(sub) == str and id == id2:
    try:
      re.compile(regx)
    except re.error:
      return {}, 400
    guardrail = {"id": id, "regx": regx, "sub": sub}
    if database.db.lookup(id) != None:
      if database.db.update(guardrail):
        return {}, 204
      else:
        return {}, 500
    else:
      if database.db.insert(guardrail):
        return {}, 201
      else:
        return {}, 500
  else:
    return {}, 400

@app.route("/guardrails/<string:id>", methods=["GET"])
def get_guardrail(id):
  """
  Read a guardrail by ID.

  Returns:
      200: {"id", "regx", "sub"} - Success
      404: {} - Not found
  """
  guardrail = database.db.lookup(id)
  if guardrail != None:
    return guardrail, 200
  else:
    return {}, 404

@app.route("/guardrails", methods=["GET"])
def get_all_guardrails():
  """
  List all guardrail IDs.

  Returns:
      200: [id1, id2, ...] - List of guardrail IDs (empty list if none)
  """
  guardrails = database.db.get_all()
  return guardrails, 200

@app.route("/guardrails/<string:id>", methods=["DELETE"])
def delete_guardrail(id):
  """
  Delete a guardrail by ID.

  Returns:
      204: {} - Deleted successfully
      404: {} - Not found
      500: {} - Database error
  """
  if database.db.lookup(id) != None:
    if database.db.delete(id):
      return {}, 204
    else:
      return {}, 500
  else:
    return {}, 404

if __name__ == "__main__":
  app.run(host="localhost", port=3001)
