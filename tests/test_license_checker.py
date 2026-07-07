"""Tests for the license_checker module."""

import pytest
from codedetect.license_checker import (
    detect_license, check_spdx, check_compatibility, analyze_license, LicenseResult,
)

from tests.conftest import (
    MIT_LICENSE_TEXT, GPL_LICENSE_TEXT, SPDX_CODE,
    NO_LICENSE_CODE, EMPTY_CODE,
)


class TestDetectLicense:
    """Tests for detect_license()."""

    def test_detect_mit_license(self):
        """Code containing MIT license text should detect 'mit'."""
        result = detect_license(MIT_LICENSE_TEXT)
        assert result is not None
        assert result.lower() == 'mit'

    def test_detect_gpl_license(self):
        """Code containing GPL license text should detect 'gpl-3.0' or 'gpl-2.0'."""
        result = detect_license(GPL_LICENSE_TEXT)
        assert result is not None
        assert 'gpl' in result.lower()

    def test_no_license_returns_none(self):
        """Code with no license should return None."""
        result = detect_license(NO_LICENSE_CODE)
        assert result is None

    def test_empty_code_returns_none(self):
        """Empty code should return None."""
        result = detect_license(EMPTY_CODE)
        assert result is None


class TestCheckSpdx:
    """Tests for check_spdx()."""

    def test_spdx_identifier_detected(self):
        """Code with SPDX identifier should be detected."""
        result = check_spdx(SPDX_CODE)
        assert result is not None
        assert result == 'MIT'

    def test_no_spdx_returns_none(self):
        """Code without SPDX identifier should return None."""
        result = check_spdx(NO_LICENSE_CODE)
        assert result is None

    def test_spdx_in_mit_license(self):
        """MIT License text should not contain an explicit SPDX identifier."""
        # MIT license text doesn't have an SPDX-License-Identifier comment
        result = check_spdx(MIT_LICENSE_TEXT)
        assert result is None


class TestCheckCompatibility:
    """Tests for check_compatibility()."""

    def test_same_license_compatible(self):
        """Same license should be 'compatible'."""
        assert check_compatibility('MIT', 'MIT') == 'compatible'
        assert check_compatibility('GPL-3.0', 'GPL-3.0') == 'compatible'

    def test_gpl3_with_mit_compatible(self):
        """GPL-3.0 and MIT should be compatible."""
        result = check_compatibility('GPL-3.0', 'MIT')
        assert result == 'compatible'

    def test_gpl3_with_apache2(self):
        """GPL-3.0 and Apache-2.0 should be 'incompatible'."""
        result = check_compatibility('GPL-3.0', 'Apache-2.0')
        assert result == 'incompatible'

    def test_mit_with_apache2(self):
        """MIT and Apache-2.0 should be compatible."""
        result = check_compatibility('MIT', 'Apache-2.0')
        assert result == 'compatible'

    def test_unknown_license_conditional(self):
        """Unknown license should return 'conditional'."""
        result = check_compatibility('MIT', 'Unknown-License')
        assert result == 'conditional'


class TestAnalyzeLicense:
    """Tests for analyze_license()."""

    def test_returns_proper_structure(self):
        """analyze_license should return a LicenseResult with proper structure."""
        result = analyze_license(MIT_LICENSE_TEXT)
        assert isinstance(result, LicenseResult)
        assert hasattr(result, 'detected')
        assert hasattr(result, 'license')
        assert hasattr(result, 'spdx')
        assert hasattr(result, 'risk')
        assert hasattr(result, 'text')

    def test_detects_mit_license(self):
        """Should detect MIT license."""
        result = analyze_license(MIT_LICENSE_TEXT)
        assert result.detected is True
        assert result.license is not None
        assert 'mit' in result.license.lower()

    def test_no_license_detected(self):
        """Code without a license should have detected=False."""
        result = analyze_license(NO_LICENSE_CODE)
        assert result.detected is False
        assert result.license is None

    def test_empty_code(self):
        """Empty code should not crash."""
        result = analyze_license(EMPTY_CODE)
        assert isinstance(result, LicenseResult)
        assert result.detected is False

    def test_risk_assessment(self):
        """MIT license should have 'low' risk."""
        result = analyze_license(MIT_LICENSE_TEXT)
        assert result.risk == 'low'
