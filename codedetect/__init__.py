"""CodeTrace - Code Provenance Detector.

A Python library for analyzing source code to detect AI-generated code,
find similar code snippets, check licenses, and extract code features.
"""

from codedetect.features import Features, extract_features, extract_features_from_ast
from codedetect.ai_detector import AIAnalysisResult, analyze_ai, get_confidence
from codedetect.similarity import (
    SimilarityMatch,
    extract_ast_hash,
    extract_token_ngrams,
    extract_function_signatures,
    jaccard_similarity,
    levenshtein_similarity,
    tfidf_cosine_similarity,
    find_similar_code,
)
from codedetect.license_checker import (
    LicenseResult,
    check_compatibility,
    check_spdx,
    detect_license,
    analyze_license,
)
from codedetect.analyzer import analyze_code, format_summary
from codedetect.patterns import AI_PATTERNS, match_patterns

__version__ = '0.1.0'

__all__ = [
    # features
    "Features",
    "extract_features",
    "extract_features_from_ast",
    # ai_detector
    "AIAnalysisResult",
    "analyze_ai",
    "get_confidence",
    # similarity
    "SimilarityMatch",
    "extract_ast_hash",
    "extract_token_ngrams",
    "extract_function_signatures",
    "jaccard_similarity",
    "levenshtein_similarity",
    "tfidf_cosine_similarity",
    "find_similar_code",
    # license_checker
    "LicenseResult",
    "detect_license",
    "check_spdx",
    "check_compatibility",
    "analyze_license",
    # analyzer
    "analyze_code",
    "format_summary",
    # patterns
    "AI_PATTERNS",
    "match_patterns",
]
