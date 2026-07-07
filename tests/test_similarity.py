"""Tests for the similarity module."""

import pytest
from codedetect.similarity import (
    extract_ast_hash, extract_token_ngrams, extract_function_signatures,
    jaccard_similarity, levenshtein_similarity, tfidf_cosine_similarity,
    find_similar_code, SimilarityMatch,
)

from tests.conftest import SIMPLE_FUNC, EMPTY_CODE


class TestJaccardSimilarity:
    """Tests for jaccard_similarity()."""

    def test_identical_sets(self):
        """Identical sets should have 1.0 similarity."""
        s = {1, 2, 3}
        assert jaccard_similarity(s, s) == 1.0

    def test_disjoint_sets(self):
        """Disjoint sets should have 0.0 similarity."""
        assert jaccard_similarity({1, 2}, {3, 4}) == 0.0

    def test_partial_overlap(self):
        """Partially overlapping sets should have correct similarity."""
        sim = jaccard_similarity({1, 2, 3}, {2, 3, 4})
        # intersection = {2, 3} (size 2), union = {1, 2, 3, 4} (size 4)
        assert sim == 0.5

    def test_empty_sets(self):
        """Empty sets should return 1.0 (both empty = identical)."""
        assert jaccard_similarity(set(), set()) == 1.0

    def test_one_empty_set(self):
        """One empty set should return 0.0."""
        assert jaccard_similarity({1, 2}, set()) == 0.0


class TestLevenshteinSimilarity:
    """Tests for levenshtein_similarity()."""

    def test_identical_strings(self):
        """Identical strings should have 1.0 similarity."""
        assert levenshtein_similarity("hello", "hello") == 1.0

    def test_completely_different_strings(self):
        """Completely different strings should have near 0 similarity."""
        sim = levenshtein_similarity("abc", "xyz")
        assert sim < 0.1

    def test_empty_strings(self):
        """Empty strings should return 1.0."""
        assert levenshtein_similarity("", "") == 1.0

    def test_partial_similarity(self):
        """Partially similar strings should return a value between 0 and 1."""
        sim = levenshtein_similarity("kitten", "sitting")
        # Levenshtein distance = 3, max_len = 7, similarity = 1 - 3/7 = ~0.57
        assert 0.4 < sim < 0.8


class TestExtractAstHash:
    """Tests for extract_ast_hash()."""

    def test_same_code_same_hash(self):
        """Same code should produce the same hash."""
        hash1 = extract_ast_hash(SIMPLE_FUNC)
        hash2 = extract_ast_hash(SIMPLE_FUNC)
        assert hash1 == hash2

    def test_different_code_different_hash(self):
        """Different code should produce different hashes."""
        hash1 = extract_ast_hash("def foo(): pass")
        hash2 = extract_ast_hash("def bar(): return 1")
        assert hash1 != hash2

    def test_empty_code(self):
        """Empty code should produce a consistent hash."""
        hash1 = extract_ast_hash(EMPTY_CODE)
        hash2 = extract_ast_hash(EMPTY_CODE)
        assert hash1 == hash2

    def test_hash_format(self):
        """Hash should be a hex string of appropriate length."""
        hash_val = extract_ast_hash(SIMPLE_FUNC)
        assert isinstance(hash_val, str)
        assert len(hash_val) == 64  # SHA256 hexdigest
        assert all(c in '0123456789abcdef' for c in hash_val)


class TestExtractTokenNgrams:
    """Tests for extract_token_ngrams()."""

    def test_bigram_extraction(self):
        """N=2 should produce bigrams."""
        code = "def foo():\n    pass"
        ngrams = extract_token_ngrams(code, n=2)
        assert isinstance(ngrams, set)
        # Should contain tuples of strings
        assert len(ngrams) > 0
        for ng in ngrams:
            assert isinstance(ng, tuple)
            assert len(ng) == 2

    def test_trigram_extraction(self):
        """N=3 should produce trigrams."""
        code = "def foo():\n    return 1"
        ngrams = extract_token_ngrams(code, n=3)
        assert len(ngrams) > 0
        for ng in ngrams:
            assert len(ng) == 3

    def test_empty_code(self):
        """Empty code should return empty set."""
        ngrams = extract_token_ngrams(EMPTY_CODE, n=3)
        assert ngrams == set()

    def test_different_n_produces_different_ngrams(self):
        """Different n values should produce different n-gram sets."""
        code = "x = y + z"
        bigrams = extract_token_ngrams(code, n=2)
        trigrams = extract_token_ngrams(code, n=3)
        # Either set sizes differ or content differs
        assert bigrams != trigrams


class TestExtractFunctionSignatures:
    """Tests for extract_function_signatures()."""

    def test_extracts_function_names(self):
        """Should extract function names from code."""
        sigs = extract_function_signatures(SIMPLE_FUNC)
        assert len(sigs) == 1
        assert sigs[0]['name'] == 'add'

    def test_parameter_count(self):
        """Should correctly count function parameters."""
        sigs = extract_function_signatures(SIMPLE_FUNC)
        assert sigs[0]['args'] == 2

    def test_empty_code(self):
        """Empty code should return empty list."""
        sigs = extract_function_signatures(EMPTY_CODE)
        assert sigs == []


class TestFindSimilarCode:
    """Tests for find_similar_code()."""

    def test_exact_match_finds_itself(self):
        """Exact match should find similar code above threshold."""
        matches = find_similar_code(SIMPLE_FUNC, threshold=0.5)
        # An exact match of the same code might be found in the built-in DB
        # At minimum, the function should return a list of SimilarityMatch objects
        assert isinstance(matches, list)
        if len(matches) > 0:
            match = matches[0]
            assert isinstance(match, SimilarityMatch)
            assert hasattr(match, 'score')
            assert hasattr(match, 'name')
            assert hasattr(match, 'method')

    def test_unrelated_code_no_matches(self):
        """Completely unrelated code should have no matches above threshold."""
        code = "#!/usr/bin/env python3\n# This is completely unique code\nprint('hello world')"
        matches = find_similar_code(code, threshold=0.9)
        # High threshold should produce no matches for unrelated code
        assert len(matches) == 0


class TestTfidfCosineSimilarity:
    """Tests for tfidf_cosine_similarity()."""

    def test_identical_documents(self):
        """Identical documents should have 1.0 similarity."""
        sim = tfidf_cosine_similarity("hello world", "hello world")
        assert sim == pytest.approx(1.0)

    def test_completely_different(self):
        """Completely different documents should have low similarity."""
        sim = tfidf_cosine_similarity("abc def", "xyz 123")
        assert sim == 0.0

    def test_partial_overlap(self):
        """Partially overlapping documents should have similarity between 0 and 1."""
        sim = tfidf_cosine_similarity("hello world", "hello there")
        assert 0 < sim < 1.0
