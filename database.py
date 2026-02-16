"""
Database Module

Instantiates a shared Repository instance for the guardrails table.
This module provides a single point of access to the database.
"""
import repository

db = repository.Repository("guardrails")
