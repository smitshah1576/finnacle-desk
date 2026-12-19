"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 1 & 2: Helper functions
    def _normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: uppercase and single spaces."""
        return " ".join(vendor.upper().split())
    
    def _format_rupees(amount: float) -> str:
        """Format amount as rupees with comma separators."""
        if float(amount).is_integer():
            return f"₹{amount:,.0f}"
        return f"₹{amount:,.2f}"
    
    # Step 3: Parse expense_date to date object
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 4: Build duplicate detection set from earlier_claims
    earlier_set = set()
    for earlier in earlier_claims:
        normalized_vendor = _normalize_vendor(earlier["vendor"])
        earlier_set.add((normalized_vendor, earlier["expense_date"]))
    
    # Step 5: Implement FIN-001 meal limit check
    grade = claim.get("grade", "").strip()
    meal_limit = rules.get("meal_limit", {})
    limit = meal_limit.get(grade)
    
    if limit is None:
        check_fin001 = {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"No meal limit found for grade '{grade}'" if grade else "No meal limit found for unknown grade",
            "passed": False
        }
    else:
        amount = claim["amount"]
        passed = amount <= limit
        check_fin001 = {
            "rule_id": "FIN-001",
            "name": "Meal limit for grade",
            "checked": f"{_format_rupees(amount)} against the grade {grade} limit of {_format_rupees(limit)}",
            "passed": passed
        }
    
    # Step 6: Implement FIN-003 deadline check
    max_age_days = rules.get("max_age_days", 30)
    age_days = (today - expense_date).days
    passed_deadline = age_days <= max_age_days
    
    check_fin003 = {
        "rule_id": "FIN-003",
        "name": "Filed within deadline",
        "checked": f"{age_days} days old (deadline: {max_age_days} days)",
        "passed": passed_deadline
    }
    
    # Step 7: Implement FIN-008 duplicate check
    normalized = _normalize_vendor(claim["vendor"])
    lookup_key = (normalized, claim["expense_date"])
    is_duplicate = lookup_key in earlier_set
    
    if is_duplicate:
        checked_desc = f"Duplicate: {normalized} on {claim['expense_date']}"
    else:
        checked_desc = "No duplicate found (unique vendor and date)"
    
    check_fin008 = {
        "rule_id": "FIN-008",
        "name": "Not a duplicate claim",
        "checked": checked_desc,
        "passed": not is_duplicate
    }
    
    # Step 8: Determine final decision and decided_by
    checks = [check_fin001, check_fin003, check_fin008]
    
    if not check_fin008["passed"]:
        # Duplicate - most serious
        decision = "refused"
        decided_by = "FIN-008"
    elif not check_fin003["passed"]:
        # Past deadline
        decision = "refused"
        decided_by = "FIN-003"
    elif all(c["passed"] for c in checks):
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or any other issue - send to manager
        decision = "manager_review"
        decided_by = ""
    
    # Step 9: Return the result dictionary
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }
