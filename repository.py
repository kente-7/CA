"""
Repository Module

Provides a Repository class for CRUD operations on Firebase Realtime Database.
Uses the Firebase REST API for database operations.
"""
import os
import requests

FIREBASE_DB = os.environ.get("FIREBASE_DB", "")
FIREBASE_URL = f"https://{FIREBASE_DB}-default-rtdb.europe-west1.firebasedatabase.app"

class Repository:
  """
  Repository class for Firebase Realtime Database operations.

  Provides methods for CRUD operations on a specified table/collection.
  """

  def __init__(self, table):
    """
    Initialize the repository with a table name.

    Args:
        table: The name of the table/collection in Firebase.
    """
    self.table = table

  def clear(self):
    """
    Delete all records in the table.
    """
    url = f"{FIREBASE_URL}/{self.table}.json"
    requests.delete(url)

  def insert(self, js):
    """
    Insert a new record into the table.

    Args:
        js: Dictionary containing the record data. Must have an 'id' field.

    Returns:
        bool: True if successful, False otherwise.
    """
    url = f"{FIREBASE_URL}/{self.table}/{js['id']}.json"
    rsp = requests.put(url, json=js)
    return rsp.status_code == 200

  def update(self, js):
    """
    Update an existing record in the table.

    Args:
        js: Dictionary containing the updated record data. Must have an 'id' field.

    Returns:
        bool: True if successful, False otherwise.
    """
    url = f"{FIREBASE_URL}/{self.table}/{js['id']}.json"
    rsp = requests.put(url, json=js)
    return rsp.status_code == 200

  def lookup(self, id):
    """
    Look up a record by ID.

    Args:
        id: The ID of the record to find.

    Returns:
        dict: The record data if found, None otherwise.
    """
    url = f"{FIREBASE_URL}/{self.table}/{id}.json"
    rsp = requests.get(url)
    if rsp.status_code == 200:
      data = rsp.json()
      if data != None:
        return data
    return None

  def get_all(self):
    """
    Get all record IDs in the table.

    Returns:
        list: List of record IDs, or empty list if none/error.
    """
    url = f"{FIREBASE_URL}/{self.table}.json"
    rsp = requests.get(url)
    if rsp.status_code == 200:
      data = rsp.json()
      if data != None:
        return list(data.keys())
    return []

  def delete(self, id):
    """
    Delete a record by ID.

    Args:
        id: The ID of the record to delete.

    Returns:
        bool: True if successful, False otherwise.
    """
    url = f"{FIREBASE_URL}/{self.table}/{id}.json"
    rsp = requests.delete(url)
    return rsp.status_code == 200
