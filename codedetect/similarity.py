"""Similarity matching module for code provenance detection.

Provides functions for computing code similarity using AST hashing,
token n-grams, Levenshtein distance, and TF-IDF cosine similarity.
"""

import ast
import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SimilarityMatch:
    """A similarity match result.

    Attributes:
        score: Similarity score between 0.0 and 1.0.
        name: Name or description of the matched code.
        code: The matched code snippet.
        method: The similarity method used.
    """
    score: float = 0.0
    name: str = ""
    code: str = ""
    method: str = ""


# ---------------------------------------------------------------------------
# Built-in code database
# ---------------------------------------------------------------------------

_BUILTIN_DATABASE: list[dict[str, str]] = [
    {
        "name": "Hello World",
        "code": "print('Hello, World!')",
    },
    {
        "name": "Simple function",
        "code": "def greet(name):\n    return f'Hello, {name}!'",
    },
    {
        "name": "Class definition",
        "code": (
            "class Person:\n"
            "    def __init__(self, name, age):\n"
            "        self.name = name\n"
            "        self.age = age\n"
            "\n"
            "    def __str__(self):\n"
            "        return f'{self.name} ({self.age})'"
        ),
    },
    {
        "name": "File reading",
        "code": "with open('file.txt', 'r') as f:\n    content = f.read()",
    },
    {
        "name": "List comprehension",
        "code": "squares = [x * x for x in range(10)]",
    },
    {
        "name": "Error handling",
        "code": (
            "try:\n"
            "    result = risky_operation()\n"
            "except ValueError as e:\n"
            "    print(f'Error: {e}')\n"
            "    result = None"
        ),
    },
    {
        "name": "CSV reading",
        "code": (
            "import csv\n"
            "\n"
            "with open('data.csv', 'r') as f:\n"
            "    reader = csv.reader(f)\n"
            "    for row in reader:\n"
            "        print(row)"
        ),
    },
    {
        "name": "JSON processing",
        "code": (
            "import json\n"
            "\n"
            "with open('data.json', 'r') as f:\n"
            "    data = json.load(f)\n"
            "    print(data)"
        ),
    },
    {
        "name": "Main guard",
        "code": (
            "def main():\n"
            "    pass\n"
            "\n"
            "if __name__ == '__main__':\n"
            "    main()"
        ),
    },
    {
        "name": "Lambda sort",
        "code": "sorted_list = sorted(items, key=lambda x: x[1])",
    },
    {
        "name": "Decorator",
        "code": (
            "from functools import wraps\n"
            "\n"
            "def timer(func):\n"
            "    @wraps(func)\n"
            "    def wrapper(*args, **kwargs):\n"
            "        result = func(*args, **kwargs)\n"
            "        return result\n"
            "    return wrapper"
        ),
    },
    {
        "name": "Enum definition",
        "code": (
            "from enum import Enum\n"
            "\n"
            "class Color(Enum):\n"
            "    RED = 1\n"
            "    GREEN = 2\n"
            "    BLUE = 3"
        ),
    },
    {
        "name": "Dataclass",
        "code": (
            "from dataclasses import dataclass\n"
            "\n"
            "@dataclass\n"
            "class Point:\n"
            "    x: float\n"
            "    y: float"
        ),
    },
    {
        "name": "Async function",
        "code": (
            "import asyncio\n"
            "\n"
            "async def fetch_data(url):\n"
            "    async with aiohttp.ClientSession() as session:\n"
            "        async with session.get(url) as response:\n"
            "            return await response.json()"
        ),
    },
    {
        "name": "Type-annotated function",
        "code": (
            "def process_items(items: list[str]) -> dict[str, int]:\n"
            "    result: dict[str, int] = {}\n"
            "    for item in items:\n"
            "        result[item] = len(item)\n"
            "    return result"
        ),
    },
    {
        "name": "Recursive function",
        "code": (
            "def factorial(n: int) -> int:\n"
            "    if n <= 1:\n"
            "        return 1\n"
            "    return n * factorial(n - 1)"
        ),
    },
    {
        "name": "Quicksort",
        "code": (
            "def quicksort(arr):\n"
            "    if len(arr) <= 1:\n"
            "        return arr\n"
            "    pivot = arr[len(arr) // 2]\n"
            "    left = [x for x in arr if x < pivot]\n"
            "    middle = [x for x in arr if x == pivot]\n"
            "    right = [x for x in arr if x > pivot]\n"
            "    return quicksort(left) + middle + quicksort(right)"
        ),
    },
    {
        "name": "Binary search",
        "code": (
            "def binary_search(arr, target):\n"
            "    left, right = 0, len(arr) - 1\n"
            "    while left <= right:\n"
            "        mid = (left + right) // 2\n"
            "        if arr[mid] == target:\n"
            "            return mid\n"
            "        elif arr[mid] < target:\n"
            "            left = mid + 1\n"
            "        else:\n"
            "            right = mid - 1\n"
            "    return -1"
        ),
    },
    {
        "name": "Mergesort",
        "code": (
            "def merge_sort(arr):\n"
            "    if len(arr) <= 1:\n"
            "        return arr\n"
            "    mid = len(arr) // 2\n"
            "    left = merge_sort(arr[:mid])\n"
            "    right = merge_sort(arr[mid:])\n"
            "    return merge(left, right)\n"
            "\n"
            "def merge(left, right):\n"
            "    result = []\n"
            "    i = j = 0\n"
            "    while i < len(left) and j < len(right):\n"
            "        if left[i] <= right[j]:\n"
            "            result.append(left[i])\n"
            "            i += 1\n"
            "        else:\n"
            "            result.append(right[j])\n"
            "            j += 1\n"
            "    result.extend(left[i:])\n"
            "    result.extend(right[j:])\n"
            "    return result"
        ),
    },
    {
        "name": "Linked list node",
        "code": (
            "class ListNode:\n"
            "    def __init__(self, val=0, next=None):\n"
            "        self.val = val\n"
            "        self.next = next\n"
            "\n"
            "def reverse_list(head):\n"
            "    prev = None\n"
            "    curr = head\n"
            "    while curr:\n"
            "        next_temp = curr.next\n"
            "        curr.next = prev\n"
            "        prev = curr\n"
            "        curr = next_temp\n"
            "    return prev"
        ),
    },
    {
        "name": "Singleton pattern",
        "code": (
            "class Singleton:\n"
            "    _instance = None\n"
            "    def __new__(cls):\n"
            "        if cls._instance is None:\n"
            "            cls._instance = super().__new__(cls)\n"
            "        return cls._instance"
        ),
    },
    {
        "name": "Observer pattern",
        "code": (
            "class Subject:\n"
            "    def __init__(self):\n"
            "        self._observers = []\n"
            "    def attach(self, observer):\n"
            "        self._observers.append(observer)\n"
            "    def notify(self, data):\n"
            "        for obs in self._observers:\n"
            "            obs.update(data)\n"
            "\n"
            "class Observer:\n"
            "    def update(self, data):\n"
            "        pass"
        ),
    },
]


# ---------------------------------------------------------------------------
# AST hashing
# ---------------------------------------------------------------------------

def extract_ast_hash(code: str) -> str:
    """Extract a hash of the normalized AST.

    Parses the code, dumps the AST with ast.dump(), normalizes whitespace,
    and returns a SHA-256 hex digest.

    Args:
        code: Source code string.

    Returns:
        SHA-256 hex digest of the normalized AST dump.
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        # Fallback: hash the raw code
        return hashlib.sha256(code.encode('utf-8')).hexdigest()

    dump = ast.dump(tree)
    # Normalize: collapse runs of whitespace
    normalized = re.sub(r'\s+', ' ', dump).strip()
    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()


# ---------------------------------------------------------------------------
# Token n-grams
# ---------------------------------------------------------------------------

def _tokenize(raw: str) -> list[str]:
    """Split code into tokens by whitespace and punctuation."""
    return re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*|[0-9]+|[^\s\w]', raw)


def extract_token_ngrams(code: str, n: int = 3) -> set[tuple[str, ...]]:
    """Extract n-grams from tokenized code.

    Args:
        code: Source code string.
        n: Size of each n-gram (default 3).

    Returns:
        A set of n-gram tuples.
    """
    tokens = _tokenize(code)
    if len(tokens) < n:
        return set()
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


# ---------------------------------------------------------------------------
# Function signatures
# ---------------------------------------------------------------------------

def extract_function_signatures(code: str) -> list[dict[str, Any]]:
    """Extract function signatures (name, param count, returns) from code.

    Parses the AST and extracts function name, argument count, and whether
    a return type annotation is present.

    Args:
        code: Source code string.

    Returns:
        List of dicts with keys 'name', 'args' (count), and 'returns' (bool).
    """
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []

    signatures: list[dict[str, Any]] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            sig: dict[str, Any] = {
                'name': node.name,
                'args': len(node.args.args),
                'returns': node.returns is not None,
            }
            signatures.append(sig)

    return signatures


# ---------------------------------------------------------------------------
# Similarity measures
# ---------------------------------------------------------------------------

def jaccard_similarity(set1: set, set2: set) -> float:
    """Compute Jaccard similarity between two sets.

    Returns |intersection| / |union|. Returns 1.0 if both sets are empty.

    Args:
        set1: First set.
        set2: Second set.

    Returns:
        Jaccard similarity score between 0.0 and 1.0.
    """
    if not set1 and not set2:
        return 1.0
    union = set1 | set2
    if not union:
        return 0.0
    intersection = set1 & set2
    return len(intersection) / len(union)


def levenshtein_similarity(s1: str, s2: str) -> float:
    """Compute normalized Levenshtein similarity.

    Returns 1 - (Levenshtein distance / max(len(s1), len(s2))).

    Args:
        s1: First string.
        s2: Second string.

    Returns:
        Normalized similarity score between 0.0 and 1.0.
    """
    if not s1 and not s2:
        return 1.0
    if not s1 or not s2:
        return 0.0

    # Ensure s1 is the shorter string for efficiency
    if len(s1) > len(s2):
        s1, s2 = s2, s1

    len1, len2 = len(s1), len(s2)

    # Wagner-Fischer algorithm (single row optimization)
    prev = list(range(len1 + 1))
    for j, char2 in enumerate(s2):
        curr = [j + 1]
        for i, char1 in enumerate(s1):
            cost = 0 if char1 == char2 else 1
            curr.append(min(
                curr[i] + 1,        # deletion
                prev[i + 1] + 1,    # insertion
                prev[i] + cost,     # substitution
            ))
        prev = curr

    distance = prev[len1]
    max_len = max(len(s1), len(s2))
    return 1.0 - (distance / max_len)


def tfidf_cosine_similarity(doc1: str, doc2: str) -> float:
    """Compute TF-IDF cosine similarity between two documents.

    Tokenizes both documents, computes term frequency-inverse document
    frequency vectors, and returns their cosine similarity.

    Args:
        doc1: First document string.
        doc2: Second document string.

    Returns:
        Cosine similarity score between 0.0 and 1.0.
    """
    tokens1 = _tokenize(doc1)
    tokens2 = _tokenize(doc2)

    if not tokens1 or not tokens2:
        return 0.0

    tf1 = Counter(tokens1)
    tf2 = Counter(tokens2)

    all_terms = set(tf1.keys()) | set(tf2.keys())
    if not all_terms:
        return 0.0

    n_docs = 2
    idf: dict[str, float] = {}
    for term in all_terms:
        doc_count = (1 if term in tf1 else 0) + (1 if term in tf2 else 0)
        idf[term] = math.log(n_docs / doc_count) + 1  # add-one smoothing

    vec1 = [tf1.get(term, 0) * idf[term] for term in all_terms]
    vec2 = [tf2.get(term, 0) * idf[term] for term in all_terms]

    dot_product = sum(a * b for a, b in zip(vec1, vec2))
    norm1 = math.sqrt(sum(a * a for a in vec1))
    norm2 = math.sqrt(sum(b * b for b in vec2))

    if norm1 == 0.0 or norm2 == 0.0:
        return 0.0

    return dot_product / (norm1 * norm2)


# ---------------------------------------------------------------------------
# Database search
# ---------------------------------------------------------------------------

def find_similar_code(code: str, threshold: float = 0.5) -> list[SimilarityMatch]:
    """Find similar code in the built-in database.

    Compares the given code against a built-in database of sample code
    snippets using multiple similarity methods and returns matches
    above the threshold.

    Methods used:
      1. AST hash (exact structural match)
      2. Token n-gram Jaccard similarity
      3. Levenshtein distance on normalized code
      4. TF-IDF cosine similarity
      5. Function signature comparison

    Args:
        code: Source code string to search for.
        threshold: Minimum similarity score (0.0 to 1.0) for a match.

    Returns:
        List of SimilarityMatch results, sorted by descending score.
    """
    if not code.strip():
        return []

    matches: list[SimilarityMatch] = []

    # Pre-compute for query code
    query_hash = extract_ast_hash(code)
    query_ngrams = extract_token_ngrams(code, n=3)
    query_sigs = extract_function_signatures(code)
    # Normalized code for Levenshtein
    query_normalized = re.sub(r'#.*', '', code)
    query_normalized = re.sub(r'\s+', ' ', query_normalized).strip()

    for entry in _BUILTIN_DATABASE:
        candidate_code = entry['code']
        candidate_name = entry['name']

        scores: list[tuple[float, str]] = []

        # 1. AST hash comparison
        try:
            candidate_hash = extract_ast_hash(candidate_code)
        except Exception:
            candidate_hash = ""

        if query_hash and candidate_hash and query_hash == candidate_hash:
            scores.append((1.0, 'ast_hash'))

        # 2. Token n-gram Jaccard
        try:
            candidate_ngrams = extract_token_ngrams(candidate_code, n=3)
            jac = jaccard_similarity(query_ngrams, candidate_ngrams)
        except Exception:
            jac = 0.0
        if jac > 0.1:
            scores.append((jac, 'jaccard'))

        # 3. Levenshtein on normalized code
        try:
            candidate_normalized = re.sub(r'#.*', '', candidate_code)
            candidate_normalized = re.sub(r'\s+', ' ', candidate_normalized).strip()
            lev = levenshtein_similarity(query_normalized, candidate_normalized)
        except Exception:
            lev = 0.0
        if lev > 0.1:
            scores.append((lev, 'levenshtein'))

        # 4. TF-IDF cosine similarity
        try:
            tfidf = tfidf_cosine_similarity(code, candidate_code)
        except Exception:
            tfidf = 0.0
        if tfidf > 0.1:
            scores.append((tfidf, 'tfidf'))

        # 5. Function signature comparison
        try:
            candidate_sigs = extract_function_signatures(candidate_code)
        except Exception:
            candidate_sigs = []
        if query_sigs and candidate_sigs:
            query_sig_set = {
                (s['name'], s['args'], s['returns']) for s in query_sigs
            }
            candidate_sig_set = {
                (s['name'], s['args'], s['returns']) for s in candidate_sigs
            }
            sig_sim = jaccard_similarity(query_sig_set, candidate_sig_set)
            if sig_sim > 0.1:
                scores.append((sig_sim, 'function_signatures'))

        if not scores:
            continue

        # Best score across all methods
        best_score, best_method = max(scores, key=lambda x: x[0])

        if best_score >= threshold:
            matches.append(SimilarityMatch(
                score=round(best_score, 4),
                name=candidate_name,
                code=candidate_code,
                method=best_method,
            ))

    # Sort by descending score
    matches.sort(key=lambda m: m.score, reverse=True)

    # Deduplicate by name, keeping highest score
    seen: set[str] = set()
    deduped: list[SimilarityMatch] = []
    for m in matches:
        if m.name not in seen:
            seen.add(m.name)
            deduped.append(m)

    return deduped
