"""
debugger.py
Core Claude API integration for SQL debugging.
Sends query + error to Claude and parses the structured response.
"""

import os
import re
import anthropic
from models import DebugRequest, DebugResponse

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

SYSTEM_PROMPT = """You are an expert SQL debugger. When given a broken SQL query and its error message, you:
1. Explain what went wrong in 2-3 plain English sentences — no jargon, no preamble.
2. Provide a corrected version of the query.
3. Briefly explain what you changed (1-2 sentences).

Always respond in this exact format:

EXPLANATION:
<plain English explanation of the error>

FIXED_QUERY:
<corrected SQL query>

CHANGES:
<what was changed and why>
"""


def debug_query(req: DebugRequest) -> DebugResponse:
    """Send query + error to Claude and return structured debug result."""

    user_message = f"""SQL Dialect: {req.dialect}

Query:
```sql
{req.query}
```

Error Message:
{req.error_message}
"""

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_message}],
    )

    raw = message.content[0].text
    return _parse_response(raw, req.query)


def _parse_response(raw: str, original_query: str) -> DebugResponse:
    """Parse Claude's structured response into a DebugResponse."""

    explanation = _extract_section(raw, "EXPLANATION")
    fixed_query = _extract_section(raw, "FIXED_QUERY")
    changes = _extract_section(raw, "CHANGES")

    # Strip SQL code fences if Claude wrapped the fixed query
    fixed_query = re.sub(r"```(?:sql)?\s*|\s*```", "", fixed_query).strip()

    return DebugResponse(
        explanation=explanation,
        original_query=original_query,
        fixed_query=fixed_query,
        changes=changes,
    )


def _extract_section(text: str, section: str) -> str:
    """Extract content between a section header and the next header."""
    pattern = rf"{section}:\s*(.*?)(?=\n[A-Z_]+:|$)"
    match = re.search(pattern, text, re.DOTALL)
    return match.group(1).strip() if match else ""
