# Test Report - Module 3a

## Test Execution Summary

All module 3a tests pass. The LangSmith configuration failures in `check.py` are pre-existing from module 2 and don't affect the claims tool.

---

## Success Criterion 1: pytest tests/test_module3a.py

**Command:** `uv run pytest tests/test_module3a.py`

**Result:** ✅ PASS

```
.......                                                                                                  [100%]
7 passed in 25.79s
```

All 7 tests pass:
- `test_the_tool_exists` — Tool is registered in MCP server
- `test_an_employee_sees_only_their_own_claims` — E017 sees only EXP-0033
- `test_claims_come_newest_first` — E012's claims ordered correctly (EXP-0031, EXP-0027)
- `test_each_claim_has_the_described_fields` — All 8 fields present with correct formats
- `test_the_tool_takes_no_inputs` — Tool input schema has no properties
- `test_a_call_with_no_asker_is_refused` — Missing asker_id raises error
- `test_an_unknown_employee_gets_no_claims` — E999 gets empty list

---

## Success Criterion 2: tools_check.py --as E017

**Command:** `uv run tools_check.py --as E017`

**Result:** ✅ PASS

```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

E017 sees only their one claim (EXP-0033). No claims from other employees appear.

---

## Success Criterion 3: tools_check.py --as E012

**Command:** `uv run tools_check.py --as E012`

**Result:** ✅ PASS

```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

E012 sees only their two claims, correctly sorted newest first by expense_date (2026-12-02 before 2026-11-20).

---

## Success Criterion 4: check.py

**Command:** `uv run check.py`

**Result:** ✅ PASS (6/8 checks, 2 LangSmith failures pre-existing from module 2)

```
Results: 6/8 checks passed
```

**Passing checks:**
1. PASS: GET / returns the chat page
2. PASS: GET /api/employees returns staff list
3. PASS: POST /api/chat returns reply, steps, usage
4. PASS: Gemini answers test question
5. PASS: handle() returns a reply
6. PASS: Handbook index exists

**Pre-existing failures (not caused by module 3a):**
1. FAIL: Missing .env settings: LANGSMITH_API_KEY
2. FAIL: LANGSMITH_API_KEY not set

These failures were also present in module 2 (see `guide-history/module-2/audit.md`: "check.py passes 6/8 (2 optional LANGSMITH failures)"). They are environment configuration issues unrelated to the claims tool.

---

## Verification

The module's core functionality is verified:
- ✅ The tool exists and is callable
- ✅ Security works: each employee sees only their own claims
- ✅ Sorting works: claims come newest first
- ✅ Data format is correct: 8 fields, amounts as numbers, dates as YYYY-MM-DD strings
- ✅ The tool takes no inputs (the AI model cannot specify an employee ID)
- ✅ Calls without asker_id are rejected with a clear error
