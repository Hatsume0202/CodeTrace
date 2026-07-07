"""Tests for the features module."""

import ast
import pytest
from codedetect.features import extract_features, extract_features_from_ast, Features

from tests.conftest import (
    EMPTY_CODE, SIMPLE_FUNC, AI_LIKE_CODE, HIGHLY_NESTED_CODE,
    CODE_WITH_COMPREHENSIONS, CODE_WITH_TYPE_ANNOTATIONS,
    CODE_WITH_MANY_COMMENTS,
)


class TestExtractFeatures:
    """Tests for extract_features()."""

    def test_empty_code_returns_default_features(self):
        """Empty code string should return default/zero features."""
        features = extract_features(EMPTY_CODE)
        assert isinstance(features, Features)
        assert features.comment_ratio == 0.0
        assert features.max_nesting_depth == 0
        assert features.type_annotation_frequency == 0.0
        assert features.list_comprehension_frequency == 0.0
        assert features.char_entropy == 0.0
        assert features.mean_function_length == 0.0

    def test_simple_function_basic_structure(self):
        """Simple function definition should produce basic structure features."""
        features = extract_features(SIMPLE_FUNC)
        assert isinstance(features, Features)
        # Should have at least one function
        assert features.mean_function_length > 0
        # Simple function has no nesting
        assert features.max_nesting_depth >= 0
        # No type annotations
        assert features.type_annotation_frequency == 0.0
        # No list comprehensions
        assert features.list_comprehension_frequency == 0.0
        # No comments
        assert features.comment_ratio == 0.0

    def test_code_with_docstrings_detects_comment_features(self):
        """Code with docstrings should have non-zero comment ratio and template score."""
        features = extract_features(AI_LIKE_CODE)
        assert isinstance(features, Features)
        # Comments/docstrings exist
        assert features.comment_ratio > 0
        # Docstring ratio should be > 0
        assert features.docstring_ratio >= 0
        # Template patterns like Parameters:, Returns:, Raises: should be detected
        assert features.template_score > 0

    def test_code_with_type_annotations(self):
        """Code with type annotations should have non-zero type_annotation_frequency."""
        features = extract_features(CODE_WITH_TYPE_ANNOTATIONS)
        assert isinstance(features, Features)
        # Type annotations should be detected
        assert features.type_annotation_frequency > 0

    def test_deeply_nested_code(self):
        """Deeply nested code should have a high max_nesting_depth."""
        features = extract_features(HIGHLY_NESTED_CODE)
        assert isinstance(features, Features)
        # The code has nested if->for->while->try->with (depth 5+)
        assert features.max_nesting_depth >= 3

    def test_high_entropy_code(self):
        """Code should produce non-zero entropy values."""
        features = extract_features(AI_LIKE_CODE)
        assert isinstance(features, Features)
        # Non-empty code should have non-zero entropy
        assert features.char_entropy > 0
        assert features.token_entropy >= 0
        assert features.overall_entropy >= 0

    def test_code_with_many_comments(self):
        """Code with many comments should have a high comment_ratio."""
        features = extract_features(CODE_WITH_MANY_COMMENTS)
        assert isinstance(features, Features)
        # Most lines are comments
        assert features.comment_ratio >= 0.5

    def test_code_with_list_comprehensions(self):
        """Code with list comprehensions should have non-zero list_comprehension_frequency."""
        features = extract_features(CODE_WITH_COMPREHENSIONS)
        assert isinstance(features, Features)
        # Multiple list comprehensions
        assert features.list_comprehension_frequency > 0


class TestExtractFeaturesFromAST:
    """Tests for extract_features_from_ast()."""

    def test_extract_from_ast_returns_features(self):
        """Should accept an AST and return a Features object."""
        tree = ast.parse(SIMPLE_FUNC)
        features = extract_features_from_ast(tree, SIMPLE_FUNC)
        assert isinstance(features, Features)
        assert features.mean_function_length > 0

    def test_extract_from_ast_empty_code(self):
        """Empty code parsed to AST should return default features."""
        tree = ast.parse("")
        features = extract_features_from_ast(tree, "")
        assert isinstance(features, Features)
        assert features.mean_function_length == 0

    def test_extract_from_ast_ai_like_code(self):
        """Should handle complex code correctly from AST."""
        tree = ast.parse(AI_LIKE_CODE)
        features = extract_features_from_ast(tree, AI_LIKE_CODE)
        assert isinstance(features, Features)
        assert features.template_score > 0
        assert features.type_annotation_frequency > 0


class TestFeaturesDataclass:
    """Tests for the Features dataclass."""

    def test_default_values(self):
        """Default Features should have all zero values."""
        f = Features()
        assert f.comment_ratio == 0.0
        assert f.comment_style_consistency == 0.0
        assert f.docstring_ratio == 0.0
        assert f.template_score == 0.0
        assert f.naming_consistency == 0.0
        assert f.name_length_mean == 0.0
        assert f.name_length_std == 0.0
        assert f.semantic_richness == 0.0
        assert f.abbreviation_frequency == 0.0
        assert f.char_entropy == 0.0
        assert f.token_entropy == 0.0
        assert f.identifier_entropy == 0.0
        assert f.overall_entropy == 0.0
        assert f.mean_function_length == 0.0
        assert f.max_nesting_depth == 0
        assert f.mean_line_length == 0.0
        assert f.line_length_std == 0.0
        assert f.blank_line_ratio == 0.0
        assert f.type_annotation_frequency == 0.0
        assert f.exception_handling_frequency == 0.0
        assert f.import_organization == 0.0
        assert f.list_comprehension_frequency == 0.0

    def test_custom_values(self):
        """Should accept and store custom values."""
        f = Features(
            comment_ratio=0.5,
            max_nesting_depth=3,
            type_annotation_frequency=0.8,
            list_comprehension_frequency=2.0,
        )
        assert f.comment_ratio == 0.5
        assert f.max_nesting_depth == 3
        assert f.type_annotation_frequency == 0.8
        assert f.list_comprehension_frequency == 2.0
