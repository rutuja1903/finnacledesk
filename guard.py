"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Pattern matches E or e followed by exactly 3 digits, as a separate word
    pattern = r"\b[Ee]\d{3}\b"
    found_ids = re.findall(pattern, text)
    
    # Normalize asker_id to uppercase for comparison
    asker_id_upper = asker_id.upper()
    
    # Check each found ID
    for staff_id in found_ids:
        if staff_id.upper() != asker_id_upper:
            # Found an ID that doesn't match the asker
            return {
                "title": "Access Restricted",
                "reason": "I can only show you your own expense claims. For other employees' information, please contact the Finance team."
            }
    
    # All IDs match the asker's (or no IDs found)
    return None
