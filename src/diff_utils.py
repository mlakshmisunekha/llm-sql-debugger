"""
diff_utils.py
Generates a line-level diff between original and fixed SQL queries.
Returns a list of diff hunks consumable by the React Monaco diff viewer.
"""

import difflib


def generate_diff(original: str, fixed: str) -> list[dict]:
    """
    Return a list of diff lines, each with:
        type: 'equal' | 'insert' | 'delete'
        content: the line text
        line_original: line number in original (or None)
        line_fixed: line number in fixed (or None)
    """
    orig_lines = original.splitlines(keepends=True)
    fixed_lines = fixed.splitlines(keepends=True)

    matcher = difflib.SequenceMatcher(None, orig_lines, fixed_lines, autojunk=False)
    result = []

    orig_line = 1
    fixed_line = 1

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            for line in orig_lines[i1:i2]:
                result.append({"type": "equal", "content": line.rstrip(), "line_original": orig_line, "line_fixed": fixed_line})
                orig_line += 1
                fixed_line += 1
        elif tag == "replace":
            for line in orig_lines[i1:i2]:
                result.append({"type": "delete", "content": line.rstrip(), "line_original": orig_line, "line_fixed": None})
                orig_line += 1
            for line in fixed_lines[j1:j2]:
                result.append({"type": "insert", "content": line.rstrip(), "line_original": None, "line_fixed": fixed_line})
                fixed_line += 1
        elif tag == "delete":
            for line in orig_lines[i1:i2]:
                result.append({"type": "delete", "content": line.rstrip(), "line_original": orig_line, "line_fixed": None})
                orig_line += 1
        elif tag == "insert":
            for line in fixed_lines[j1:j2]:
                result.append({"type": "insert", "content": line.rstrip(), "line_original": None, "line_fixed": fixed_line})
                fixed_line += 1

    return result
