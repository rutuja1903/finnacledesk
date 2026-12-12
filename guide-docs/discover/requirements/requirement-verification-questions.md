# Requirement Verification Questions - Module 2

## Question 1: Handling malformed handbook sections
If a section in the handbook has a heading that matches `RULE_ID_PATTERN` but no content before the next heading (empty text), should we:

A. Skip that rule entirely and not include it in the results  
B. Include it with an empty string for the text field  
**C. Include it with an empty string (this shouldn't happen in the real handbook)** ← Recommended  
D. Other (please describe)

**Why:** Option C treats the data as-is and lets downstream code handle empty rules if needed. The test expects exactly 12 rules, so skipping would break expectations.

[Answer]: B
Include it with an empty string (this shouldn't happen in the real handbook

## Question 2: Score boundary enforcement
When converting Chroma's cosine distance to a score (1 - distance), if the calculated score falls outside [0, 1] due to floating-point precision:

A. Clip it to the nearest boundary (0 or 1)  
**B. Use max(0.0, min(1.0, score)) to ensure it stays in range** ← Recommended  
C. Leave it as-is and let it go slightly outside the range  
D. Other (please describe)

**Why:** Option B guarantees the score stays in [0, 1] as the docstring requires, handling any edge cases from floating-point math.

[Answer]: B B. Use max(0.0, min(1.0, score)) to ensure it stays in range

---

## Question 3: Rule ID extraction strategy in found_rule_ids()
When searching the reply text for rule IDs, should we:

A. Find all IDs with regex `RULE_ID` pattern, then filter to only those in passages  
**B. Find all IDs with regex, deduplicate while preserving first occurrence order, then filter** ← Recommended  
C. Search for exact rule IDs from passages in the reply text  
D. Other (please describe)

**Why:** Option B matches the requirement "in the order the reply first names them" and handles cases where an ID appears multiple times. The test shows "FIN-001" appears twice but should return only once.

[Answer]: B Find all IDs with regex, deduplicate while preserving first occurrence order, then filter

---

## Question 4: Case sensitivity for rule ID matching
When a reply mentions a rule ID, should matching be:

A. Case-insensitive (fin-001 matches FIN-001)  
**B. Case-sensitive (only FIN-001 matches FIN-001)** ← Recommended  
C. Case-insensitive but normalize to uppercase in results  
D. Other (please describe)

**Why:** The pattern `RULE_ID` matches uppercase format `[A-Z]+-\d{3}`, and the handbook uses uppercase consistently. The LLM is instructed to cite using the exact format.

[Answer]: B Case-sensitive (only FIN-001 matches FIN-001

---

## Assumptions

1. **The handbook structure is consistent**: Every rule starts with a heading matching `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`), and rule text continues until the next heading or end of document.

2. **The cleaned markdown is well-formed**: The `clean_markdown()` function has already removed Google Docs artifacts, so we can rely on the heading format being clean.

3. **Chroma collection query returns expected format**: The `query()` method returns a dict with keys like `ids`, `distances`, `metadatas`, and `documents`, matching Chroma 1.5.9 API.

4. **TOP_K is sufficient**: The constant `TOP_K = 5` provides enough context for the LLM without overwhelming it.

5. **Rule IDs are unique**: Each rule_id appears exactly once in the handbook, so we can use them as unique identifiers in Chroma.

6. **Empty passages list is valid**: If the index doesn't exist or search fails, `passages` will be empty, and `found_rule_ids()` should return an empty list.
