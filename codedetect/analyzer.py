"""Analysis entry point for code provenance detection.

Provides a unified interface that runs AI detection, similarity matching,
and license checking on source code, returning a comprehensive result.
"""

from typing import Any

from codedetect.features import extract_features
from codedetect.ai_detector import analyze_ai, get_confidence
from codedetect.similarity import find_similar_code
from codedetect.license_checker import analyze_license


def analyze_code(code: str) -> dict[str, Any]:
    """Run full analysis on source code.

    Performs AI generation detection, similar code lookup, and license
    analysis, then returns a comprehensive result dictionary.

    Args:
        code: Source code string to analyze.

    Returns:
        A dictionary with keys:
            - overall: dict with summary info
            - ai_analysis: AI analysis result as dict
            - open_source: list of similar code matches as dicts
            - license: license analysis result as dict
    """
    # Run all three analyses
    ai_result = analyze_ai(code)
    similar_matches = find_similar_code(code)
    lic_result = analyze_license(code)

    # Compute lines count
    lines_count = len(code.split('\n')) if code.strip() else 0

    # Determine overall risk level
    probability = ai_result.probability
    confidence = get_confidence(probability)

    # Determine license risk
    lic_risk = lic_result.risk

    # Build summary description
    if probability > 0.8:
        ai_summary = "Likely AI-generated"
        ai_risk = "high"
    elif probability > 0.5:
        ai_summary = "Possibly AI-generated"
        ai_risk = "medium"
    else:
        ai_summary = "Likely human-written"
        ai_risk = "low"

    has_open_source_match = len(similar_matches) > 0
    has_license = lic_result.detected or lic_result.spdx is not None

    # Compute overall risk level (highest among AI risk, license risk, open source)
    risk_map = {"low": 0, "medium": 1, "high": 2, "unknown": 0, "green": 0, "yellow": 1, "red": 2}
    risk_labels = ["low", "medium", "high"]

    risks = [risk_map.get(ai_risk, 0)]
    if has_open_source_match:
        risks.append(1)  # medium
    risks.append(risk_map.get(lic_risk, 0))

    overall_risk = risk_labels[max(risks)] if max(risks) < len(risk_labels) else "medium"

    overall = {
        'summary': ai_summary,
        'ai_probability': round(probability, 4),
        'confidence': confidence,
        'risk_level': overall_risk,
        'lines_count': lines_count,
        'has_open_source_match': has_open_source_match,
        'has_license': has_license,
    }

    # AI analysis as dict
    ai_dict = {
        'probability': ai_result.probability,
        'comment_score': ai_result.comment_score,
        'naming_score': ai_result.naming_score,
        'entropy_score': ai_result.entropy_score,
        'structure_score': ai_result.structure_score,
        'type_score': ai_result.type_score,
        'template_score': ai_result.template_score,
        'pattern_score': ai_result.pattern_score,
        'features': {
            'comment_ratio': ai_result.features.comment_ratio,
            'docstring_ratio': ai_result.features.docstring_ratio,
            'naming_consistency': ai_result.features.naming_consistency,
            'name_length_mean': ai_result.features.name_length_mean,
            'overall_entropy': ai_result.features.overall_entropy,
            'max_nesting_depth': ai_result.features.max_nesting_depth,
            'mean_function_length': ai_result.features.mean_function_length,
            'type_annotation_frequency': ai_result.features.type_annotation_frequency,
            'blank_line_ratio': ai_result.features.blank_line_ratio,
        },
    }

    # Open source matches as list of dicts
    open_source_list = [
        {
            'score': m.score,
            'name': m.name,
            'code': m.code,
            'method': m.method,
        }
        for m in similar_matches
    ]

    # License result as dict
    license_dict = {
        'detected': lic_result.detected,
        'license': lic_result.license,
        'spdx': lic_result.spdx,
        'risk': lic_result.risk,
        'text': lic_result.text,
    }

    return {
        'overall': overall,
        'ai_analysis': ai_dict,
        'open_source': open_source_list,
        'license': license_dict,
    }


def format_summary(result: dict[str, Any]) -> str:
    """Format analysis result as a readable summary string.

    Args:
        result: The result dict from analyze_code().

    Returns:
        A formatted multi-line string summarizing the analysis.
    """
    overall = result['overall']
    ai = result['ai_analysis']
    license_info = result['license']
    open_source = result['open_source']

    lines: list[str] = []
    lines.append("=" * 60)
    lines.append("  CodeTrace Analysis Report")
    lines.append("=" * 60)
    lines.append("")

    # Overall section
    lines.append("[Overall]")
    lines.append(f"  Summary:        {overall['summary']}")
    lines.append(f"  AI Probability: {overall['ai_probability']:.1%}")
    lines.append(f"  Confidence:     {overall['confidence']}")
    lines.append(f"  Risk Level:     {overall['risk_level']}")
    lines.append(f"  Lines of Code:  {overall['lines_count']}")
    lines.append("")

    # AI analysis section
    lines.append("[AI Analysis]")
    lines.append(f"  Comment Score:    {ai['comment_score']:.3f}")
    lines.append(f"  Naming Score:     {ai['naming_score']:.3f}")
    lines.append(f"  Entropy Score:    {ai['entropy_score']:.3f}")
    lines.append(f"  Structure Score:  {ai['structure_score']:.3f}")
    lines.append(f"  Type Score:       {ai['type_score']:.3f}")
    lines.append(f"  Template Score:   {ai['template_score']:.3f}")
    lines.append(f"  Pattern Score:    {ai['pattern_score']:.3f}")
    lines.append("")

    # Key features
    feat = ai['features']
    lines.append("[Key Features]")
    lines.append(f"  Comment Ratio:          {feat['comment_ratio']:.3f}")
    lines.append(f"  Docstring Ratio:        {feat['docstring_ratio']:.3f}")
    lines.append(f"  Naming Consistency:     {feat['naming_consistency']:.3f}")
    lines.append(f"  Mean Name Length:       {feat['name_length_mean']:.2f}")
    lines.append(f"  Overall Entropy:        {feat['overall_entropy']:.3f}")
    lines.append(f"  Max Nesting Depth:      {feat['max_nesting_depth']}")
    lines.append(f"  Mean Function Length:   {feat['mean_function_length']:.1f}")
    lines.append(f"  Type Annotation Freq:   {feat['type_annotation_frequency']:.3f}")
    lines.append(f"  Blank Line Ratio:       {feat['blank_line_ratio']:.3f}")
    lines.append("")

    # License section
    lines.append("[License Analysis]")
    lines.append(f"  Detected:  {license_info['detected']}")
    if license_info['license']:
        lines.append(f"  License:   {license_info['license']}")
    if license_info['spdx']:
        lines.append(f"  SPDX:      {license_info['spdx']}")
    lines.append(f"  Risk:      {license_info['risk']}")
    lines.append(f"  Detail:    {license_info['text']}")
    lines.append("")

    # Open source matches
    lines.append("[Open Source Matches]")
    if open_source:
        for match in open_source:
            lines.append(f"  - [{match['method']}] {match['name']} "
                         f"(score: {match['score']:.3f})")
    else:
        lines.append("  No significant matches found in the built-in database.")
    lines.append("")

    lines.append("=" * 60)

    return '\n'.join(lines)
