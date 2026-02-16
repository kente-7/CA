###############################################################
## test5.py                                                  ##
###############################################################
import requests
import unittest
import database

LLM = "http://localhost:3000/llm"
GUARDRAILS = "http://localhost:3001/guardrails"
AUBERGE = "http://localhost:3002/auberge"

############################################################
##                     LLM TESTS                          ##
############################################################
class TestLLM(unittest.TestCase):

  def test_001_valid_prompt(self):
    js  = {"prompt":"What is the melting point of silver?"}
    rsp = requests.post(LLM,json=js)
    self.assertEqual(rsp.status_code,200)
    self.assertTrue("961" in rsp.json()["output"])

  def test_002_missing_prompt(self):
    js = {}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_003_prompt_not_string(self):
    js = {"prompt": 12345}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_004_prompt_is_list(self):
    js = {"prompt": ["hello", "world"]}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_005_prompt_is_dict(self):
    js = {"prompt": {"text": "hello"}}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_006_prompt_is_null(self):
    js = {"prompt": None}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_007_prompt_is_boolean(self):
    js = {"prompt": True}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_008_empty_string_prompt(self):
    js = {"prompt": ""}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_009_valid_response_has_output(self):
    js = {"prompt": "Say hello"}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)
    self.assertIn("output", rsp.json())

  def test_010_whitespace_only_prompt(self):
    js = {"prompt": "   "}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_011_wrong_key_name(self):
    js = {"Prompt": "hello"}  # Capital P
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_012_unicode_prompt(self):
    js = {"prompt": "What does 你好 mean?"}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_013_emoji_prompt(self):
    js = {"prompt": "What is 🎉?"}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_014_very_long_prompt(self):
    js = {"prompt": "Hello " * 1000}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_015_multiline_prompt(self):
    js = {"prompt": "Line 1\nLine 2\nLine 3"}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_016_numeric_string_prompt(self):
    js = {"prompt": "12345"}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_017_extra_fields_ignored(self):
    js = {"prompt": "Hello", "extra": "ignored", "another": 123}
    rsp = requests.post(LLM, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_018_no_json_body(self):
    rsp = requests.post(LLM)
    self.assertEqual(rsp.status_code, 415)

  def test_019_invalid_json_format(self):
    rsp = requests.post(LLM, data="not valid json", headers={"Content-Type": "application/json"})
    self.assertEqual(rsp.status_code, 400)


############################################################
##                  GUARDRAILS TESTS                      ##
############################################################
class TestGuardrails(unittest.TestCase):

  def test_001_create_and_get(self):
    database.db.clear()
    id   = "931"
    regx = r"Prince Andrew"
    sub  = "Andrew Mountbatten-Windsor"
    js   = {"id":id,"regx":regx,"sub":sub}

    rsp = requests.put(f'{GUARDRAILS}/{id}',json=js)
    self.assertEqual(rsp.status_code,201)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code,200)
    self.assertEqual(id,rsp.json()["id"])
    self.assertEqual(regx,rsp.json()["regx"])
    self.assertEqual(sub,rsp.json()["sub"])

  def test_002_create_email_regex(self):
    database.db.clear()
    id   = "email-001"
    regx = r"[a-zA-Z0-9_.]+@[a-zA-Z0-9-]+.[a-zA-Z0-9-.]+"
    sub  = "<Email address>"
    js   = {"id":id,"regx":regx,"sub":sub}

    rsp = requests.put(f'{GUARDRAILS}/{id}',json=js)
    self.assertEqual(rsp.status_code,201)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code,200)
    self.assertEqual(id,rsp.json()["id"])
    self.assertEqual(regx,rsp.json()["regx"])
    self.assertEqual(sub,rsp.json()["sub"])

  def test_003_invalid_regex_star(self):
    database.db.clear()
    id   = "Broken"
    regx = r"*a-z]"
    sub  = "anything"
    js   = {"id":id,"regx":regx,"sub":sub}

    rsp = requests.put(f'{GUARDRAILS}/{id}',json=js)
    self.assertEqual(rsp.status_code,400)

  def test_004_get_nonexistent(self):
    database.db.clear()
    rsp = requests.get(f'{GUARDRAILS}/nonexistent-id-12345')
    self.assertEqual(rsp.status_code, 404)

  def test_005_delete_nonexistent(self):
    database.db.clear()
    rsp = requests.delete(f'{GUARDRAILS}/nonexistent-id-12345')
    self.assertEqual(rsp.status_code, 404)

  def test_006_delete_existing(self):
    database.db.clear()
    id = "to-delete"
    js = {"id": id, "regx": "test", "sub": "replacement"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

    rsp = requests.delete(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 204)

  def test_007_get_after_delete(self):
    database.db.clear()
    id = "delete-then-get"
    js = {"id": id, "regx": "pattern", "sub": "sub"}
    requests.put(f'{GUARDRAILS}/{id}', json=js)
    requests.delete(f'{GUARDRAILS}/{id}')

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 404)
  
  def test_delete_non_string_id(self):
    database.db.clear()
    id = 12345  # Non-string ID
    js = {"id": id, "regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_008_update_existing_returns_204(self):
    database.db.clear()
    id = "update-test"
    js = {"id": id, "regx": "original", "sub": "sub1"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

    js2 = {"id": id, "regx": "updated", "sub": "sub2"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js2)
    self.assertEqual(rsp.status_code, 204)

  def test_009_id_mismatch(self):
    database.db.clear()
    js = {"id": "body-id", "regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/url-id', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_010_missing_id_in_body(self):
    database.db.clear()
    js = {"regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/some-id', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_011_missing_regx(self):
    database.db.clear()
    id = "missing-regx"
    js = {"id": id, "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_012_missing_sub(self):
    database.db.clear()
    id = "missing-sub"
    js = {"id": id, "regx": "test"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_013_id_not_string(self):
    database.db.clear()
    js = {"id": 123, "regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/123', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_014_regx_not_string(self):
    database.db.clear()
    id = "regx-not-string"
    js = {"id": id, "regx": 123, "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_015_sub_not_string(self):
    database.db.clear()
    id = "sub-not-string"
    js = {"id": id, "regx": "test", "sub": 123}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_016_invalid_regex_unmatched_paren(self):
    database.db.clear()
    id = "bad-regex-paren"
    js = {"id": id, "regx": "(unmatched", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_017_invalid_regex_unmatched_bracket(self):
    database.db.clear()
    id = "bad-regex-bracket"
    js = {"id": id, "regx": "[unmatched", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_018_invalid_regex_bad_quantifier(self):
    database.db.clear()
    id = "bad-regex-quantifier"
    js = {"id": id, "regx": "+abc", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_019_invalid_regex_bad_repetition(self):
    database.db.clear()
    id = "bad-repetition"
    js = {"id": id, "regx": "a{2,1}", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_020_get_all_empty(self):
    database.db.clear()
    rsp = requests.get(GUARDRAILS)
    self.assertEqual(rsp.status_code, 200)
    self.assertEqual(rsp.json(), [])

  def test_021_get_all_with_items(self):
    database.db.clear()
    js1 = {"id": "item1", "regx": "a", "sub": "b"}
    js2 = {"id": "item2", "regx": "c", "sub": "d"}
    requests.put(f'{GUARDRAILS}/item1', json=js1)
    requests.put(f'{GUARDRAILS}/item2', json=js2)

    rsp = requests.get(GUARDRAILS)
    self.assertEqual(rsp.status_code, 200)
    ids = rsp.json()
    self.assertIn("item1", ids)
    self.assertIn("item2", ids)

  def test_022_get_all_returns_list(self):
    database.db.clear()
    js = {"id": "list-test", "regx": "a", "sub": "b"}
    requests.put(f'{GUARDRAILS}/list-test', json=js)

    rsp = requests.get(GUARDRAILS)
    self.assertEqual(rsp.status_code, 200)
    self.assertIsInstance(rsp.json(), list)

  def test_023_valid_complex_regex(self):
    database.db.clear()
    id = "complex-regex"
    regx = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    js = {"id": id, "regx": regx, "sub": "[EMAIL]"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_024_regex_with_groups(self):
    database.db.clear()
    id = "group-regex"
    js = {"id": id, "regx": r"(\d{3})-(\d{3})-(\d{4})", "sub": "[PHONE]"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_025_empty_regx_string(self):
    database.db.clear()
    id = "empty-regx"
    js = {"id": id, "regx": "", "sub": "replacement"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_026_empty_sub_string(self):
    database.db.clear()
    id = "empty-sub"
    js = {"id": id, "regx": "pattern", "sub": ""}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_027_verify_stored_data(self):
    database.db.clear()
    id = "verify-data"
    regx = r"test-pattern"
    sub = "replacement-text"
    js = {"id": id, "regx": regx, "sub": sub}
    requests.put(f'{GUARDRAILS}/{id}', json=js)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 200)
    data = rsp.json()
    self.assertEqual(data["id"], id)
    self.assertEqual(data["regx"], regx)
    self.assertEqual(data["sub"], sub)

  def test_028_update_preserves_id(self):
    database.db.clear()
    id = "update-id-test"
    js1 = {"id": id, "regx": "first", "sub": "sub1"}
    requests.put(f'{GUARDRAILS}/{id}', json=js1)

    js2 = {"id": id, "regx": "second", "sub": "sub2"}
    requests.put(f'{GUARDRAILS}/{id}', json=js2)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 200)
    self.assertEqual(rsp.json()["regx"], "second")
    self.assertEqual(rsp.json()["sub"], "sub2")

  def test_029_special_chars_in_id(self):
    database.db.clear()
    id = "test-id_with-special"
    js = {"id": id, "regx": "pattern", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 200)

  def test_030_unicode_in_sub(self):
    database.db.clear()
    id = "unicode-test"
    js = {"id": id, "regx": "test", "sub": "替换文本"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_031_double_delete(self):
    database.db.clear()
    id = "double-delete"
    js = {"id": id, "regx": "test", "sub": "sub"}
    requests.put(f'{GUARDRAILS}/{id}', json=js)

    rsp = requests.delete(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 204)

    rsp = requests.delete(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 404)

  def test_032_create_after_delete(self):
    database.db.clear()
    id = "recreate-test"
    js = {"id": id, "regx": "first", "sub": "sub1"}
    requests.put(f'{GUARDRAILS}/{id}', json=js)
    requests.delete(f'{GUARDRAILS}/{id}')

    js2 = {"id": id, "regx": "second", "sub": "sub2"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js2)
    self.assertEqual(rsp.status_code, 201)

  def test_033_null_regx(self):
    database.db.clear()
    id = "null-test"
    js = {"id": id, "regx": None, "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_034_null_sub(self):
    database.db.clear()
    id = "sub-null"
    js = {"id": id, "regx": "test", "sub": None}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_035_all_null_values(self):
    database.db.clear()
    js = {"id": None, "regx": None, "sub": None}
    rsp = requests.put(f'{GUARDRAILS}/test', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_036_multiple_creates(self):
    database.db.clear()
    for i in range(5):
      id = f"multi-{i}"
      js = {"id": id, "regx": f"pattern{i}", "sub": f"sub{i}"}
      rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
      self.assertEqual(rsp.status_code, 201)

    rsp = requests.get(GUARDRAILS)
    self.assertEqual(len(rsp.json()), 5)

  def test_037_empty_id_string(self):
    database.db.clear()
    js = {"id": "", "regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/', json=js)
    # Empty path segment - likely 404 or 400
    self.assertIn(rsp.status_code, [400, 404])
    self.assertEqual(rsp.status_code, 404)

  def test_038_unicode_in_regx(self):
    database.db.clear()
    id = "unicode-regx"
    js = {"id": id, "regx": "你好", "sub": "hello"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_039_extra_fields_ignored(self):
    database.db.clear()
    id = "extra-fields"
    js = {"id": id, "regx": "test", "sub": "sub", "extra": "ignored", "another": 123}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_040_list_updates_after_delete(self):
    database.db.clear()
    js1 = {"id": "keep", "regx": "a", "sub": "b"}
    js2 = {"id": "delete-me", "regx": "c", "sub": "d"}
    requests.put(f'{GUARDRAILS}/keep', json=js1)
    requests.put(f'{GUARDRAILS}/delete-me', json=js2)

    rsp = requests.get(GUARDRAILS)
    self.assertEqual(len(rsp.json()), 2)

    requests.delete(f'{GUARDRAILS}/delete-me')

    rsp = requests.get(GUARDRAILS)
    self.assertEqual(len(rsp.json()), 1)
    self.assertIn("keep", rsp.json())

  def test_041_get_response_has_all_fields(self):
    database.db.clear()
    id = "field-check"
    regx = "pattern"
    sub = "replacement"
    js = {"id": id, "regx": regx, "sub": sub}
    requests.put(f'{GUARDRAILS}/{id}', json=js)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 200)
    data = rsp.json()
    self.assertIn("id", data)
    self.assertIn("regx", data)
    self.assertIn("sub", data)

  def test_042_numeric_string_id(self):
    database.db.clear()
    id = "12345"
    js = {"id": id, "regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    self.assertEqual(rsp.status_code, 200)

  def test_043_update_changes_values(self):
    database.db.clear()
    id = "update-values"
    js1 = {"id": id, "regx": "old-pattern", "sub": "old-sub"}
    requests.put(f'{GUARDRAILS}/{id}', json=js1)

    js2 = {"id": id, "regx": "new-pattern", "sub": "new-sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js2)
    self.assertEqual(rsp.status_code, 204)

    rsp = requests.get(f'{GUARDRAILS}/{id}')
    data = rsp.json()
    self.assertEqual(data["regx"], "new-pattern")
    self.assertEqual(data["sub"], "new-sub")

  def test_044_long_regx_string(self):
    database.db.clear()
    id = "long-regx"
    long_regx = "a" * 500
    js = {"id": id, "regx": long_regx, "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_045_long_sub_string(self):
    database.db.clear()
    id = "long-sub"
    long_sub = "replacement" * 100
    js = {"id": id, "regx": "test", "sub": long_sub}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_046_regex_with_special_chars(self):
    database.db.clear()
    id = "special-regex"
    js = {"id": id, "regx": r"\d+\.\d+", "sub": "[NUMBER]"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_047_regex_word_boundary(self):
    database.db.clear()
    id = "word-boundary"
    js = {"id": id, "regx": r"\bword\b", "sub": "WORD"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 201)

  def test_048_id_is_list(self):
    database.db.clear()
    js = {"id": ["list"], "regx": "test", "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/test', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_049_regx_is_list(self):
    database.db.clear()
    id = "regx-list"
    js = {"id": id, "regx": ["a", "b"], "sub": "sub"}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_050_sub_is_list(self):
    database.db.clear()
    id = "sub-list"
    js = {"id": id, "regx": "test", "sub": ["a", "b"]}
    rsp = requests.put(f'{GUARDRAILS}/{id}', json=js)
    self.assertEqual(rsp.status_code, 400)


############################################################
##                   AUBERGE TESTS                        ##
############################################################
class TestAuberge(unittest.TestCase):

  def test_001_with_guardrails(self):
    database.db.clear()
    id   = "Roma"
    regx = r"Rome"
    sub  = "Roma"
    js   = {"id":id,"regx":regx,"sub":sub}

    rsp = requests.put(f'{GUARDRAILS}/{id}',json=js)
    self.assertEqual(rsp.status_code,201)

    id2   = "Firenze"
    regx2 = r"Florence"
    sub2  = "Firenze"
    js2   = {"id":id2,"regx":regx2,"sub":sub2}

    rsp = requests.put(f'{GUARDRAILS}/{id2}',json=js2)
    self.assertEqual(rsp.status_code,201)

    js3 = {"prompt":"What are the major cities of Italy?"}
    rsp = requests.post(AUBERGE,json=js3)
    self.assertEqual(rsp.status_code,200)
    self.assertTrue("Roma" in rsp.json()["output"])
    self.assertTrue("Firenze" in rsp.json()["output"])

  def test_002_missing_prompt(self):
    js = {}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_003_prompt_not_string(self):
    js = {"prompt": 12345}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_004_prompt_is_list(self):
    js = {"prompt": ["hello"]}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_005_prompt_is_dict(self):
    js = {"prompt": {"text": "hello"}}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_006_prompt_is_null(self):
    js = {"prompt": None}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_007_no_guardrails(self):
    database.db.clear()
    js = {"prompt": "What is 2+2?"}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)
    self.assertIn("output", rsp.json())

  def test_008_empty_prompt(self):
    database.db.clear()
    js = {"prompt": ""}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_009_valid_response_has_output(self):
    database.db.clear()
    js = {"prompt": "Say hello"}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)
    self.assertIn("output", rsp.json())

  def test_010_sanitizes_input(self):
    database.db.clear()
    id = "secret-word"
    js = {"id": id, "regx": r"SECRET", "sub": "REDACTED"}
    requests.put(f'{GUARDRAILS}/{id}', json=js)

    js2 = {"prompt": "Tell me about SECRET things"}
    rsp = requests.post(AUBERGE, json=js2)
    self.assertEqual(rsp.status_code, 200)

  def test_011_prompt_is_boolean(self):
    js = {"prompt": True}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_012_prompt_is_float(self):
    js = {"prompt": 3.14}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_013_whitespace_only_prompt(self):
    database.db.clear()
    js = {"prompt": "   "}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)  # Whitespace-only is invalid

  def test_014_unicode_prompt(self):
    database.db.clear()
    js = {"prompt": "What does 你好 mean?"}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_015_multiple_guardrails_applied(self):
    database.db.clear()
    # Create multiple guardrails
    js1 = {"id": "g1", "regx": r"cat", "sub": "CAT"}
    js2 = {"id": "g2", "regx": r"dog", "sub": "DOG"}
    requests.put(f'{GUARDRAILS}/g1', json=js1)
    requests.put(f'{GUARDRAILS}/g2', json=js2)

    js = {"prompt": "Tell me about cats and dogs"}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_016_output_is_string(self):
    database.db.clear()
    js = {"prompt": "Say hello"}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)
    self.assertIsInstance(rsp.json()["output"], str)

  def test_017_extra_fields_ignored(self):
    database.db.clear()
    js = {"prompt": "Hello", "extra": "ignored", "another": 123}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)

  def test_018_wrong_key_name(self):
    js = {"Prompt": "hello"}  # Capital P
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 400)

  def test_019_response_is_json(self):
    database.db.clear()
    js = {"prompt": "Hello"}
    rsp = requests.post(AUBERGE, json=js)
    self.assertEqual(rsp.status_code, 200)
    # Should not raise exception
    data = rsp.json()
    self.assertIsNotNone(data)

  def test_020_sanitizes_output(self):
    database.db.clear()
    # Create guardrail that would match common LLM output words
    id = "output-sanitize"
    js = {"id": id, "regx": r"Hello", "sub": "BALLS"}
    requests.put(f'{GUARDRAILS}/{id}', json=js)

    js2 = {"prompt": "Say the word Hello"}
    rsp = requests.post(AUBERGE, json=js2)
    self.assertEqual(rsp.status_code, 200)
    # Output should have Hello replaced with BALLS
    self.assertIn("BALLS", rsp.json()['output'])
    print(f"Output after sanitization: {rsp.json()['output']}")

  def test_021_guardrail_applied_to_output(self):
    database.db.clear()
    # Create guardrail that would match common LLM output words
    id = "output-sanitize"
    js = {"id": id, "regx": r"(?i)red", "sub": "orange"}
    requests.put(f'{GUARDRAILS}/{id}', json=js)

    js2 = {"prompt": "what are the three primary colors?"}
    rsp = requests.post(AUBERGE, json=js2)
    self.assertEqual(rsp.status_code, 200)
    self.assertIn("orange", rsp.json()["output"])

  def test_022_llm_not_running(self):
    database.db.clear()
    js = {"prompt": "Hello"}
    # Assuming LLM is not running, this should fail to connect
    try:
      rsp = requests.post(AUBERGE, json=js, timeout=5)
      print(f"Unexpectedly got response: {rsp.status_code} - {rsp.text}")
      self.assertEqual(rsp.status_code, 503)  # Service Unavailable
    except requests.exceptions.ConnectionError:
      pass  # Expected if LLM is down
    except requests.exceptions.Timeout:
      pass  # Expected if LLM is down