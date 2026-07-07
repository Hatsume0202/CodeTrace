"""License checking module for code provenance detection.

Detects software licenses from source code headers using regex patterns,
checks SPDX identifiers, and assesses license compatibility and risk.
"""

import re
from dataclasses import dataclass, field
from typing import Any


@dataclass
class LicenseResult:
    """Result of license analysis.

    Attributes:
        detected: Whether a license was detected.
        license: License key (e.g. 'mit', 'gpl-3.0') or None.
        spdx: SPDX identifier (e.g. 'MIT', 'GPL-3.0-only') or None.
        risk: Risk level ('low', 'medium', 'high', or 'unknown').
        text: Human-readable description of the finding.
    """
    detected: bool = False
    license: str | None = None
    spdx: str | None = None
    risk: str = "unknown"
    text: str = ""


# ---------------------------------------------------------------------------
# License database
# ---------------------------------------------------------------------------

_LICENSE_PATTERNS: dict[str, dict[str, Any]] = {
    'mit': {
        'spdx': 'MIT',
        'risk': 'low',
        'patterns': [
            r'MIT\s+License',
            r'Permission is hereby granted',
            r'THE SOFTWARE IS PROVIDED "AS IS"',
            r'THE SOFTWARE IS PROVIDED \'\'AS IS\'\'',
        ],
    },
    'gpl-2.0': {
        'spdx': 'GPL-2.0-only',
        'risk': 'medium',
        'patterns': [
            r'GNU\s+GENERAL\s+PUBLIC\s+LICENSE',
            r'Version\s*2,\s*of\s+the\s+License',
            r'GNU General Public License v2',
            r'GPL[\s-]+2',
        ],
    },
    'gpl-3.0': {
        'spdx': 'GPL-3.0-only',
        'risk': 'medium',
        'patterns': [
            r'GNU\s+GENERAL\s+PUBLIC\s+LICENSE',
            r'Version\s*3,\s*of\s+the\s+License',
            r'GNU General Public License v3',
            r'GPL[\s-]+3',
        ],
    },
    'apache-2.0': {
        'spdx': 'Apache-2.0',
        'risk': 'low',
        'patterns': [
            r'Apache\s+License',
            r'Version\s*2\.0',
            r'Licensed under the Apache License',
            r'http://www\.apache\.org/licenses/LICENSE-2\.0',
        ],
    },
    'bsd-2-clause': {
        'spdx': 'BSD-2-Clause',
        'risk': 'low',
        'patterns': [
            r'BSD\s+2[-\s]Clause',
            r'Redistributions of source code must retain',
            r'Redistributions in binary form must reproduce',
            r'BSD 2-Clause',
        ],
    },
    'bsd-3-clause': {
        'spdx': 'BSD-3-Clause',
        'risk': 'low',
        'patterns': [
            r'BSD\s+3[-\s]Clause',
            r'Redistribution and use in source and binary',
            r'BSD 3-Clause',
            r'Neither the name of',
        ],
    },
    'lgpl-2.1': {
        'spdx': 'LGPL-2.1-only',
        'risk': 'medium',
        'patterns': [
            r'GNU\s+LESSER\s+GENERAL\s+PUBLIC\s+LICENSE',
            r'Version\s*2\.1',
            r'LGPL[\s-]+2\.1',
        ],
    },
    'lgpl-3.0': {
        'spdx': 'LGPL-3.0-only',
        'risk': 'medium',
        'patterns': [
            r'GNU\s+LESSER\s+GENERAL\s+PUBLIC\s+LICENSE',
            r'Version\s*3',
            r'LGPL[\s-]+3',
        ],
    },
    'mpl-2.0': {
        'spdx': 'MPL-2.0',
        'risk': 'medium',
        'patterns': [
            r'Mozilla\s+Public\s+License',
            r'MPL[\s-]+2',
            r'http://www\.mozilla\.org/MPL/2\.0/',
        ],
    },
    'agpl-3.0': {
        'spdx': 'AGPL-3.0-only',
        'risk': 'high',
        'patterns': [
            r'GNU\s+AFFERO\s+GENERAL\s+PUBLIC\s+LICENSE',
            r'AGPL[\s-]+3',
            r'GNU Affero General Public License v3',
        ],
    },
}


# ---------------------------------------------------------------------------
# Compatibility matrix
# ---------------------------------------------------------------------------

_COMPATIBILITY_MATRIX: dict[str, dict[str, str]] = {
    'mit': {
        'mit': 'compatible',
        'gpl-2.0': 'compatible',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'compatible',
    },
    'gpl-2.0': {
        'mit': 'compatible',
        'gpl-2.0': 'compatible',
        'gpl-3.0': 'conditional',
        'apache-2.0': 'incompatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'incompatible',
        'agpl-3.0': 'incompatible',
    },
    'gpl-3.0': {
        'mit': 'compatible',
        'gpl-2.0': 'conditional',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'incompatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'conditional',
        'agpl-3.0': 'compatible',
    },
    'apache-2.0': {
        'mit': 'compatible',
        'gpl-2.0': 'incompatible',
        'gpl-3.0': 'incompatible',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'incompatible',
    },
    'bsd-2-clause': {
        'mit': 'compatible',
        'gpl-2.0': 'compatible',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'compatible',
    },
    'bsd-3-clause': {
        'mit': 'compatible',
        'gpl-2.0': 'compatible',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'compatible',
    },
    'lgpl-2.1': {
        'mit': 'compatible',
        'gpl-2.0': 'compatible',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'incompatible',
    },
    'lgpl-3.0': {
        'mit': 'compatible',
        'gpl-2.0': 'compatible',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'incompatible',
    },
    'mpl-2.0': {
        'mit': 'compatible',
        'gpl-2.0': 'conditional',
        'gpl-3.0': 'conditional',
        'apache-2.0': 'compatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'compatible',
        'lgpl-3.0': 'compatible',
        'mpl-2.0': 'compatible',
        'agpl-3.0': 'incompatible',
    },
    'agpl-3.0': {
        'mit': 'compatible',
        'gpl-2.0': 'incompatible',
        'gpl-3.0': 'compatible',
        'apache-2.0': 'incompatible',
        'bsd-2-clause': 'compatible',
        'bsd-3-clause': 'compatible',
        'lgpl-2.1': 'incompatible',
        'lgpl-3.0': 'incompatible',
        'mpl-2.0': 'incompatible',
        'agpl-3.0': 'compatible',
    },
}


# ---------------------------------------------------------------------------
# Detection functions
# ---------------------------------------------------------------------------

def detect_license(code: str) -> str | None:
    """Detect license from code header comments.

    Scans the first portion of code for license pattern matches.
    Returns the license key (e.g. 'mit', 'gpl-3.0') or None if no
    license is detected.

    Args:
        code: Source code string.

    Returns:
        License key string or None.
    """
    if not code.strip():
        return None

    # Only check the first portion of the file (header comments)
    header = code[:2000]

    best_key: str | None = None
    best_score = 0

    for lic_key, lic_info in _LICENSE_PATTERNS.items():
        score = 0
        for pattern_str in lic_info['patterns']:
            try:
                pattern = re.compile(pattern_str, re.IGNORECASE | re.MULTILINE)
                matches = pattern.findall(header)
                score += len(matches)
            except re.error:
                continue

        if score > best_score:
            best_score = score
            best_key = lic_key

    return best_key if best_score > 0 else None


def check_spdx(code: str) -> str | None:
    """Check for SPDX license identifier in code.

    Looks for patterns like:
        SPDX-License-Identifier: MIT
        SPDX-License-Identifier: GPL-3.0-only

    Args:
        code: Source code string.

    Returns:
        SPDX identifier string if found, None otherwise.
    """
    if not code.strip():
        return None

    # Check header area only
    header = code[:2000]

    spdx_pattern = re.compile(
        r'SPDX-License-Identifier:\s*([^\s\n]+)',
        re.IGNORECASE | re.MULTILINE,
    )
    match = spdx_pattern.search(header)
    if match:
        return match.group(1).strip()

    return None


def check_compatibility(license1: str, license2: str) -> str:
    """Check compatibility between two licenses.

    Uses a compatibility matrix. Returns:
        'compatible'  - Licenses can be combined.
        'conditional' - Some conditions apply.
        'incompatible' - Licenses cannot be combined.

    Args:
        license1: License key for the first license (e.g. 'mit').
        license2: License key for the second license.

    Returns:
        'compatible', 'conditional', or 'incompatible'.
    """
    lc1 = license1.lower()
    lc2 = license2.lower()

    # Same license is always compatible
    if lc1 == lc2:
        return 'compatible'

    # Look up in matrix
    if lc1 in _COMPATIBILITY_MATRIX:
        row = _COMPATIBILITY_MATRIX[lc1]
        if lc2 in row:
            return row[lc2]

    # Try reverse lookup
    if lc2 in _COMPATIBILITY_MATRIX:
        row = _COMPATIBILITY_MATRIX[lc2]
        if lc1 in row:
            return row[lc1]

    # Unknown license
    return 'conditional'


# ---------------------------------------------------------------------------
# Full analysis
# ---------------------------------------------------------------------------

def analyze_license(code: str) -> LicenseResult:
    """Full license analysis of code.

    Combines detect_license() and check_spdx() to produce a comprehensive
    license analysis result with risk assessment.

    Risk levels:
        - 'low': MIT, BSD, Apache-2.0
        - 'medium': GPL, LGPL, MPL
        - 'high': AGPL

    Args:
        code: Source code string to analyze.

    Returns:
        LicenseResult with detected license, SPDX, risk, and description.
    """
    if not code.strip():
        return LicenseResult(
            detected=False,
            license=None,
            spdx=None,
            risk='unknown',
            text='No code provided.',
        )

    # 1. Check for SPDX identifier (most reliable)
    spdx_id = check_spdx(code)

    # 2. Detect license from patterns
    detected_key = detect_license(code)

    # If SPDX was found but pattern detection didn't match, map SPDX to key
    if spdx_id and detected_key is None:
        for key, info in _LICENSE_PATTERNS.items():
            if info['spdx'].lower() == spdx_id.lower():
                detected_key = key
                break

    # Build result
    if detected_key is None and spdx_id is None:
        return LicenseResult(
            detected=False,
            license=None,
            spdx=None,
            risk='unknown',
            text='No license detected in code header.',
        )

    lic_info = _LICENSE_PATTERNS.get(detected_key) if detected_key else None

    if detected_key and lic_info:
        spdx = spdx_id or lic_info['spdx']
        risk = lic_info['risk']
        lic_name = detected_key.upper()
        text = f"License detected: {lic_name} (SPDX: {spdx}). Risk level: {risk}."
    elif spdx_id:
        # SPDX found but no matching known license
        risk = 'unknown'
        text = f"SPDX identifier found: {spdx_id}, but no known license pattern matched."
    else:
        risk = 'unknown'
        text = 'No license detected.'

    return LicenseResult(
        detected=detected_key is not None,
        license=detected_key,
        spdx=spdx_id,
        risk=risk,
        text=text,
    )
