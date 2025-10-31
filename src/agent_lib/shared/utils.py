"""
Utility functions for the Agent Library.
"""

def merge_dicts(a: dict, b: dict) -> dict:
    """
    Deep-merge two dictionaries.
    Values in `b` override those in `a`. Nested dicts are merged recursively.

    Args:
        a: Base dictionary.
        b: Dictionary to merge on top of `a`.

    Returns:
        A new merged dictionary.
    """
    result = a.copy()
    for key, val in b.items():
        if key in result and isinstance(result[key], dict) and isinstance(val, dict):
            result[key] = merge_dicts(result[key], val)
        else:
            result[key] = val
    return result
