"""Tests for the ai_detector module."""

import pytest
from codedetect.ai_detector import analyze_ai, AIAnalysisResult, get_confidence

from tests.conftest import EMPTY_CODE, SIMPLE_PRINT, AI_LIKE_CODE


class TestAnalyzeAI:
    """Tests for analyze_ai()."""

    def test_simple_code_low_probability(self):
        """Very simple code should have low AI probability (simple code is ambiguous)."""
        result = analyze_ai(SIMPLE_PRINT)
        assert isinstance(result, AIAnalysisResult)
        # Simple print statement should have low AI probability
        assert result.probability < 0.6

    def test_ai_like_code_higher_probability(self):
        """Code with AI-like features should have higher probability."""
        result = analyze_ai(AI_LIKE_CODE)
        assert isinstance(result, AIAnalysisResult)
        # AI-like code (heavy docstrings, type annotations, structured comments)
        # should have higher AI probability than simple code
        simple_result = analyze_ai(SIMPLE_PRINT)
        assert result.probability > simple_result.probability

    def test_empty_code_handled_gracefully(self):
        """Empty code should be handled gracefully without errors."""
        result = analyze_ai(EMPTY_CODE)
        assert isinstance(result, AIAnalysisResult)
        # Empty code should have 0 probability
        assert result.probability == 0.0
        # All scores should be 0
        assert result.comment_score == 0.0
        assert result.naming_score == 0.0
        assert result.structure_score == 0.0
        assert result.type_score == 0.0

    def test_code_with_no_comments(self):
        """Code with no comments should have template_score of 0."""
        result = analyze_ai(SIMPLE_PRINT)
        assert isinstance(result, AIAnalysisResult)
        # No comment templates means template_score should be 0
        assert result.template_score == 0.0

    def test_result_structure(self):
        """Verify result structure has all required fields."""
        result = analyze_ai(AI_LIKE_CODE)
        assert isinstance(result, AIAnalysisResult)
        # All score fields should be present
        assert hasattr(result, 'probability')
        assert hasattr(result, 'comment_score')
        assert hasattr(result, 'naming_score')
        assert hasattr(result, 'entropy_score')
        assert hasattr(result, 'structure_score')
        assert hasattr(result, 'type_score')
        assert hasattr(result, 'template_score')
        assert hasattr(result, 'pattern_score')
        assert hasattr(result, 'features')
        # Scores should be in 0-1 range
        for attr in ['comment_score', 'naming_score', 'entropy_score',
                      'structure_score', 'type_score', 'template_score',
                      'pattern_score']:
            score = getattr(result, attr)
            assert 0.0 <= score <= 1.0, f"{attr} = {score} not in [0, 1]"
        assert 0.0 <= result.probability <= 1.0


class TestGetConfidence:
    """Tests for get_confidence()."""

    def test_low_confidence(self):
        """Probability < 0.5 should return 'low'."""
        assert get_confidence(0.0) == 'low'
        assert get_confidence(0.3) == 'low'
        assert get_confidence(0.49) == 'low'

    def test_medium_confidence(self):
        """Probability between 0.5 and 0.8 should return 'medium'."""
        assert get_confidence(0.5) == 'medium'
        assert get_confidence(0.79) == 'medium'

    def test_high_confidence(self):
        """Probability > 0.8 should return 'high'."""
        assert get_confidence(0.81) == 'high'
        assert get_confidence(0.9) == 'high'
        assert get_confidence(1.0) == 'high'

    def test_boundary_values(self):
        """Test boundary values at 0.5 and 0.8."""
        assert get_confidence(0.5) == 'medium'
        assert get_confidence(0.8) == 'medium'  # 0.8 inclusive in medium
        assert get_confidence(0.801) == 'high'
