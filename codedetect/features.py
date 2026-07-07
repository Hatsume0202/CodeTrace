"""Feature extraction module for code provenance detection.

Extracts a comprehensive set of features from Python source code using AST
analysis, token analysis, and statistical measures.
"""

import ast
import math
import re
import tokenize
import io
import statistics
from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from codedetect.patterns import match_patterns


# ---------------------------------------------------------------------------
# Data Container
# ---------------------------------------------------------------------------

@dataclass
class Features:
    """Container for all extracted code features."""

    # Comment Features
    comment_ratio: float = 0.0
    comment_style_consistency: float = 0.0
    docstring_ratio: float = 0.0
    template_score: float = 0.0

    # Naming Features
    naming_consistency: float = 0.0
    name_length_mean: float = 0.0
    name_length_std: float = 0.0
    semantic_richness: float = 0.0
    abbreviation_frequency: float = 0.0

    # Entropy Features
    char_entropy: float = 0.0
    token_entropy: float = 0.0
    identifier_entropy: float = 0.0
    overall_entropy: float = 0.0

    # Structural Features
    mean_function_length: float = 0.0
    max_nesting_depth: int = 0
    mean_line_length: float = 0.0
    line_length_std: float = 0.0
    blank_line_ratio: float = 0.0

    # Type & Exception Features
    type_annotation_frequency: float = 0.0
    exception_handling_frequency: float = 0.0
    import_organization: float = 0.0

    # Repetition Features
    list_comprehension_frequency: float = 0.0


# ---------------------------------------------------------------------------
# Entropy helpers
# ---------------------------------------------------------------------------

def _shannon_entropy(items: list[Any]) -> float:
    """Compute Shannon entropy of a sequence of items."""
    if not items:
        return 0.0
    counter = Counter(items)
    total = len(items)
    entropy = 0.0
    for count in counter.values():
        p = count / total
        if p > 0:
            entropy -= p * math.log2(p)
    return entropy


# ---------------------------------------------------------------------------
# Comment extraction helpers
# ---------------------------------------------------------------------------

def _extract_comment_lines(code: str) -> list[int]:
    """Extract line numbers (0-indexed) that contain comments."""
    comment_lines: list[int] = []
    try:
        tokens = tokenize.generate_tokens(io.StringIO(code).readline)
        for tok in tokens:
            if tok.type == tokenize.COMMENT:
                # tokenize gives 1-indexed lines
                comment_lines.append(tok.start[0] - 1)
    except tokenize.TokenError:
        # Fallback: use regex
        for i, line in enumerate(code.split('\n')):
            stripped = line.strip()
            if stripped.startswith('#'):
                comment_lines.append(i)
    return comment_lines


def _extract_docstring_lines(code: str) -> list[int]:
    """Extract line numbers (0-indexed) that are part of docstrings."""
    docstring_lines: list[int] = []
    lines = code.split('\n')
    # Match triple-quoted strings (both """ and ''')
    pattern = re.compile(r'""".*?"""|\'\'\'.*?\'\'\'', re.DOTALL)
    for match in pattern.finditer(code):
        start_line = code[:match.start()].count('\n')
        end_line = code[:match.end()].count('\n')
        for line_no in range(start_line, end_line + 1):
            if line_no < len(lines):
                docstring_lines.append(line_no)
    return docstring_lines


# ---------------------------------------------------------------------------
# Naming style helpers
# ---------------------------------------------------------------------------

_SNAKE_CASE_RE = re.compile(r'^[a-z][a-z0-9]*(_[a-z0-9]+)*$')
_CAMEL_CASE_RE = re.compile(r'^[a-z][a-zA-Z0-9]*$')
_PASCAL_CASE_RE = re.compile(r'^[A-Z][a-zA-Z0-9]*$')
_UPPER_CASE_RE = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)*$')
_MULTI_WORD_RE = re.compile(r'[a-z][A-Z]|[a-z]_[a-z]')
_ABBREVIATION_PATTERN = re.compile(r'^[a-z]{1,2}$|^[A-Z]{1,2}$|^[A-Z][a-z]{1}$')

_COMMON_ABBREVS: set[str] = {
    'num', 'ctx', 'max', 'min', 'avg', 'sum', 'len', 'tmp',
    'buf', 'val', 'var', 'arg', 'pos', 'idx', 'col', 'row',
    'str', 'int', 'flt', 'ptr', 'ref', 'ret', 'cnt', 'err',
    'msg', 'src', 'dst', 'lhs', 'rhs', 'fn', 'cb', 'cfg',
}


def _classify_style(name: str) -> str | None:
    """Classify an identifier name into a naming style."""
    if _SNAKE_CASE_RE.match(name):
        return 'snake'
    if _CAMEL_CASE_RE.match(name):
        return 'camel'
    if _PASCAL_CASE_RE.match(name):
        return 'pascal'
    if _UPPER_CASE_RE.match(name):
        return 'upper'
    return None


def _is_abbreviation(name: str) -> bool:
    """Check if a name looks like an abbreviation."""
    if len(name) < 3:
        return True
    if bool(_ABBREVIATION_PATTERN.match(name)):
        return True
    if name.lower() in _COMMON_ABBREVS:
        return True
    return False


# ---------------------------------------------------------------------------
# Identifier extraction
# ---------------------------------------------------------------------------

def _extract_identifiers(tree: ast.AST) -> list[str]:
    """Extract all user-defined identifier names from the AST."""
    names: list[str] = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.append(node.name)
            all_args = (
                node.args.args + node.args.kwonlyargs + node.args.posonlyargs
            )
            for arg in all_args:
                if arg.arg not in ('self', 'cls'):
                    names.append(arg.arg)
            if node.args.vararg:
                names.append(node.args.vararg.arg)
            if node.args.kwarg:
                names.append(node.args.kwarg.arg)
        elif isinstance(node, ast.ClassDef):
            names.append(node.name)
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    names.append(target.id)
                elif isinstance(target, (ast.Tuple, ast.List)):
                    for elt in target.elts:
                        if isinstance(elt, ast.Name):
                            names.append(elt.id)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.append(node.id)

    return names


# ---------------------------------------------------------------------------
# Nesting depth
# ---------------------------------------------------------------------------

_NESTING_NODES = (
    ast.If, ast.While, ast.For, ast.AsyncFor,
    ast.Try, ast.With, ast.AsyncWith,
    ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
)


def _compute_max_nesting_depth(tree: ast.AST) -> int:
    """Compute the maximum nesting depth of control structures."""

    def _depth(node: ast.AST, current: int) -> int:
        max_depth = current
        for child in ast.iter_child_nodes(node):
            if isinstance(child, _NESTING_NODES):
                child_depth = _depth(child, current + 1)
            else:
                child_depth = _depth(child, current)
            if child_depth > max_depth:
                max_depth = child_depth
        return max_depth

    return _depth(tree, 0)


# ---------------------------------------------------------------------------
# Token-level helpers
# ---------------------------------------------------------------------------

def _tokenize_code(code: str) -> list[str]:
    """Split code into tokens by non-alphanumeric separators."""
    return re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*|[0-9]+|[^\s\w]', code)


# ---------------------------------------------------------------------------
# Comment style consistency
# ---------------------------------------------------------------------------

def _compute_comment_style_consistency(code: str) -> float:
    """Check if docstrings use a consistent style (\"\"\" vs ''').

    Returns 1.0 if only one style used, 0.0 if both, 0.5 if none.
    """
    has_double = '"""' in code
    has_single = "'''" in code

    if has_double and has_single:
        return 0.0
    if has_double or has_single:
        return 1.0
    return 0.5


# ---------------------------------------------------------------------------
# Main extraction functions
# ---------------------------------------------------------------------------

def extract_features(code: str) -> Features:
    """Extract all features from source code string.

    Parses the code with ast.parse(), handles syntax errors gracefully,
    and extracts a comprehensive set of features.

    Args:
        code: Raw Python source code.

    Returns:
        Features dataclass with all extracted feature values.
    """
    features = Features()

    if not code.strip():
        return features

    # Parse AST
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return features

    return extract_features_from_ast(tree, code)


def extract_features_from_ast(tree: ast.AST, code: str) -> Features:
    """Extract features from an already-parsed AST.

    Args:
        tree: An already-parsed AST node.
        code: The original source code string (required for text-level features).

    Returns:
        Features dataclass with all extracted feature values.
    """
    features = Features()
    lines = code.split('\n')
    total_lines = len(lines)

    if total_lines == 0:
        return features

    # -------------------------------------------------------------------
    # Comment features
    # -------------------------------------------------------------------
    comment_line_nums = _extract_comment_lines(code)
    docstring_line_nums = _extract_docstring_lines(code)

    # Total comment lines (comments + docstrings)
    all_comment_lines: set[int] = set(comment_line_nums) | set(docstring_line_nums)
    comment_count = len(all_comment_lines)
    features.comment_ratio = comment_count / total_lines if total_lines > 0 else 0.0

    # Docstring ratio = docstring lines / comment lines
    docstring_count = len(docstring_line_nums)
    features.docstring_ratio = (
        docstring_count / comment_count if comment_count > 0 else 0.0
    )

    # Comment style consistency
    features.comment_style_consistency = _compute_comment_style_consistency(code)

    # Template score = count of Parameters:/Returns:/Raises: / total lines
    template_pattern = re.compile(
        r'(Parameters?|Returns?|Raises?|Examples?|Note|Warning|See\s+Also'
        r'|References?|Attributes?|Yields?|Type\s+Error|Value\s+Error)\s*:',
        re.IGNORECASE,
    )
    template_matches = template_pattern.findall(code)
    features.template_score = (
        min(1.0, len(template_matches) / max(1, total_lines) * 10)
    )

    # -------------------------------------------------------------------
    # Naming features
    # -------------------------------------------------------------------
    identifiers = _extract_identifiers(tree)

    if identifiers:
        # Naming consistency: dominant styling proportion
        style_counts: Counter[str] = Counter()
        for name in identifiers:
            style = _classify_style(name)
            if style:
                style_counts[style] += 1

        if style_counts:
            total_ids = sum(style_counts.values())
            dominant = max(style_counts.values())
            features.naming_consistency = dominant / total_ids
        else:
            features.naming_consistency = 0.5

        # Name length statistics
        lengths = [len(name) for name in identifiers]
        features.name_length_mean = statistics.mean(lengths)
        features.name_length_std = (
            statistics.stdev(lengths) if len(lengths) > 1 else 0.0
        )

        # Semantic richness: proportion of multi-word names
        multi_word = sum(
            1 for name in identifiers if bool(_MULTI_WORD_RE.search(name))
        )
        features.semantic_richness = multi_word / len(identifiers)

        # Abbreviation frequency
        abbrev_count = sum(1 for name in identifiers if _is_abbreviation(name))
        features.abbreviation_frequency = abbrev_count / len(identifiers)

    # -------------------------------------------------------------------
    # Entropy features
    # -------------------------------------------------------------------
    # Character entropy
    chars = list(code)
    features.char_entropy = _shannon_entropy(chars)

    # Token entropy
    tokens = _tokenize_code(code)
    features.token_entropy = _shannon_entropy(tokens)

    # Identifier entropy
    if identifiers:
        features.identifier_entropy = _shannon_entropy(identifiers)

    # Overall entropy = average of the three
    entropy_values = [v for v in
                      (features.char_entropy, features.token_entropy, features.identifier_entropy)
                      if v > 0]
    features.overall_entropy = (
        statistics.mean(entropy_values) if entropy_values else 0.0
    )

    # -------------------------------------------------------------------
    # Structural features
    # -------------------------------------------------------------------
    # Mean function length
    function_lengths: list[int] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if hasattr(node, 'end_lineno') and hasattr(node, 'lineno'):
                func_len = node.end_lineno - node.lineno
                function_lengths.append(func_len)

    if function_lengths:
        features.mean_function_length = statistics.mean(function_lengths)

    # Max nesting depth
    features.max_nesting_depth = _compute_max_nesting_depth(tree)

    # Line length statistics
    non_empty_lines = [l for l in lines if l.strip()]
    if non_empty_lines:
        line_lengths = [len(l) for l in non_empty_lines]
        features.mean_line_length = statistics.mean(line_lengths)
        features.line_length_std = (
            statistics.stdev(line_lengths) if len(line_lengths) > 1 else 0.0
        )

    # Blank line ratio
    blank_count = sum(1 for l in lines if not l.strip())
    features.blank_line_ratio = blank_count / total_lines if total_lines > 0 else 0.0

    # -------------------------------------------------------------------
    # Type & Exception features
    # -------------------------------------------------------------------
    # Type annotation frequency: annotated functions / total functions
    annotated_funcs = 0
    total_funcs = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            total_funcs += 1
            has_annotation = node.returns is not None
            if not has_annotation:
                for arg in node.args.args + node.args.kwonlyargs + node.args.posonlyargs:
                    if arg.annotation is not None:
                        has_annotation = True
                        break
            if has_annotation:
                annotated_funcs += 1

    features.type_annotation_frequency = (
        annotated_funcs / total_funcs if total_funcs > 0 else 0.0
    )

    # Exception handling frequency: count try/except/raise nodes normalized
    exception_node_count = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.Try, ast.Raise, ast.ExceptHandler)):
            exception_node_count += 1
    # Normalize: cap at 1.0
    features.exception_handling_frequency = min(1.0, exception_node_count / max(1, total_lines) * 5)

    # Import organization
    pattern_counts = match_patterns(code)
    total_import_matches = pattern_counts.get('import_patterns', 0)
    features.import_organization = min(1.0, total_import_matches / 3.0)

    # -------------------------------------------------------------------
    # Repetition features
    # -------------------------------------------------------------------
    # List comprehension frequency: count of ListComp nodes / total statements
    comp_count = 0
    stmt_count = 0
    for node in ast.walk(tree):
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
            comp_count += 1
        if isinstance(node, (
                ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef,
                ast.Assign, ast.AugAssign, ast.AnnAssign,
                ast.Expr, ast.Return, ast.If, ast.While, ast.For, ast.AsyncFor,
                ast.Try, ast.With, ast.AsyncWith, ast.Raise, ast.Import, ast.ImportFrom,
        )):
            stmt_count += 1

    features.list_comprehension_frequency = (
        comp_count / stmt_count if stmt_count > 0 else 0.0
    )

    return features
