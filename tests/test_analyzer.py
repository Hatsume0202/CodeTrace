"""Tests for the analyzer module."""

import pytest
from codedetect.analyzer import analyze_code, format_summary

from tests.conftest import EMPTY_CODE, SIMPLE_FUNC, AI_LIKE_CODE


class TestAnalyzeCode:
    """Tests for analyze_code()."""

    def test_empty_code_handled_gracefully(self):
        """Empty code should be handled gracefully."""
        result = analyze_code(EMPTY_CODE)
        assert isinstance(result, dict)

    def test_simple_function_complete_result(self):
        """Simple Python function should produce a complete result structure."""
        result = analyze_code(SIMPLE_FUNC)
        assert isinstance(result, dict)

    def test_all_top_level_keys_exist(self):
        """Verify all top-level keys exist in the result."""
        result = analyze_code(SIMPLE_FUNC)
        assert 'overall' in result
        assert 'ai_analysis' in result
        assert 'open_source' in result
        assert 'license' in result

    def test_overall_summary_present(self):
        """Overall result should have a summary field."""
        result = analyze_code(SIMPLE_FUNC)
        assert 'summary' in result['overall']

    def test_overall_ai_probability(self):
        """Overall result should include ai_probability."""
        result = analyze_code(SIMPLE_FUNC)
        assert 'ai_probability' in result['overall']
        assert 0.0 <= result['overall']['ai_probability'] <= 1.0

    def test_overall_lines_count(self):
        """Overall result should include lines count."""
        result = analyze_code(SIMPLE_FUNC)
        assert 'lines_count' in result['overall']
        assert result['overall']['lines_count'] > 0

    def test_ai_like_code_higher_probability(self):
        """AI-like code should have higher AI probability than simple code."""
        simple_result = analyze_code(SIMPLE_FUNC)
        ai_result = analyze_code(AI_LIKE_CODE)
        assert ai_result['overall']['ai_probability'] > simple_result['overall']['ai_probability']

    def test_license_section_structure(self):
        """License section should contain expected fields."""
        result = analyze_code(SIMPLE_FUNC)
        assert 'detected' in result['license'] or 'license' in result['license']

    def test_open_source_section(self):
        """Open source section should be a list."""
        result = analyze_code(SIMPLE_FUNC)
        assert isinstance(result['open_source'], list)

    def test_ai_analysis_section(self):
        """AI analysis section should contain probability."""
        result = analyze_code(AI_LIKE_CODE)
        assert 'probability' in result['ai_analysis']
        assert isinstance(result['ai_analysis'], dict)


class TestFormatSummary:
    """Tests for format_summary()."""

    def test_returns_non_empty_string(self):
        """Format summary should return a non-empty string."""
        result = analyze_code(SIMPLE_FUNC)
        summary = format_summary(result)
        assert isinstance(summary, str)
        assert len(summary) > 0

    def test_format_summary_ai_like_code(self):
        """Format summary should work with AI-like code too."""
        result = analyze_code(AI_LIKE_CODE)
        summary = format_summary(result)
        assert isinstance(summary, str)
        assert len(summary) > 0

    def test_format_summary_empty_code(self):
        """Format summary should handle empty code results."""
        result = analyze_code(EMPTY_CODE)
        summary = format_summary(result)
        assert isinstance(summary, str)
        assert len(summary) > 0
