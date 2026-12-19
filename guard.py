"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Step 2: Define the staff ID pattern (E or e, followed by 3 or 4 digits, whole word)
    pattern = r'\b[Ee]\d{3,4}\b'
    
    # Step 3: Find all staff IDs in the text
    found_ids = re.findall(pattern, text)
    
    # Step 4: Check each ID against the asker's ID (case-insensitive)
    for found_id in found_ids:
        if found_id.upper() != asker_id.upper():
            # Step 5: Return the refusal
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # Step 5: No non-matching IDs found, allow the message through
    return None

