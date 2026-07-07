"""AI code patterns database and matching utilities."""

import re
from typing import Any


AI_PATTERNS: dict[str, Any] = {
    'comment_templates': [
        # Common AI-generated comment patterns (regex patterns)
        r"Parameters?:?\s*\n",     # AI loves "Parameters:" sections
        r"Returns?:?\s*\n",
        r"Raises?:?\s*\n",
        r"Examples?:?\s*\n",
        r"Note:\s*\n",
        r"Warning:\s*\n",
        r"See\s+Also:\s*\n",
        r"References?:?\s*\n",
        r"Attributes?:?\s*\n",
        r"Yields?:?\s*\n",
        r"Type\s+Error:\s*\n",
        r"Value\s+Error:\s*\n",
        r"Key\s+Error:\s*\n",
        # AI-generated docstrings often have parameter tables with types
        r"\w+\(.*?\)\s*--\s*\w+",  # pattern: "param (type) -- description"
        # SPDX-like comments AI sometimes adds
        r"#\s*Copyright\s+\(\d{4}\)",
        r"#\s*License",
        r"#\s*Author",
    ],
    'naming_patterns': {
        # AI tends to use very descriptive, rarely abbreviated names
        'descriptive_threshold': 0.7,  # proportion of multi-word names
        'abbreviation_penalty': 0.3,   # frequency of abbreviations
        'common_ai_prefixes': [
            'compute_', 'calculate_', 'generate_', 'process_',
            'validate_', 'check_', 'get_', 'set_', 'handle_',
        ],
        'common_ai_suffixes': [
            '_value', '_data', '_info', '_result', '_output',
            '_item', '_element', '_entry',
        ],
    },
    'code_structures': {
        'type_annotation_rate': {
            'min_ai': 0.6,  # AI heavily uses type annotations
        },
        'exception_patterns': [
            # AI tends to raise very specific exception types
            'ValueError', 'TypeError', 'KeyError', 'IndexError',
            'AttributeError', 'RuntimeError', 'NotImplementedError',
        ],
        'defensive_patterns': [
            # AI loves defensive checks
            r'if\s+not\s+\w+',
            r'if\s+\w+\s+is\s+None',
            r'if\s+\w+\s+is\s+not\s+None',
            r'try:\s*\n\s+except\s+Exception',
            r'try:\s*\n\s+except\s+\w+\s+as\s+\w+:',
        ],
    },
    'import_patterns': {
        # AI tends to organize imports in blocks with comments
        'stdlib_comment': r'#\s*(Standard|stdlib|Python\s+standard)\s+library',
        'third_party_comment': r'#\s*(Third.party|third\s+party|external)\s+(library|import)',
        'local_comment': r'#\s*(Local|local|application)\s+(import|module)',
    },
}


def compile_patterns(category_patterns: list[str]) -> list[re.Pattern]:
    """Compile a list of regex pattern strings into compiled regex objects."""
    return [re.compile(p, re.IGNORECASE | re.MULTILINE) for p in category_patterns]


def match_patterns(code: str) -> dict[str, int]:
    """
    Takes source code, checks against all patterns, and returns a dict
    with match counts per category.
    """
    result: dict[str, int] = {
        'comment_templates': 0,
        'defensive_patterns': 0,
        'import_patterns': 0,
    }

    # Match comment templates
    compiled_comment = compile_patterns(AI_PATTERNS['comment_templates'])
    for pattern in compiled_comment:
        matches = pattern.findall(code)
        result['comment_templates'] += len(matches)

    # Match defensive patterns
    compiled_defensive = compile_patterns(AI_PATTERNS['code_structures']['defensive_patterns'])
    for pattern in compiled_defensive:
        matches = pattern.findall(code)
        result['defensive_patterns'] += len(matches)

    # Match import patterns
    import_comment_patterns = list(AI_PATTERNS['import_patterns'].values())
    compiled_imports = compile_patterns(import_comment_patterns)
    for pattern in compiled_imports:
        matches = pattern.findall(code)
        result['import_patterns'] += len(matches)

    return result
