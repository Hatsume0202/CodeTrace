/* ============================================================
   CodeTrace - 代码溯源检测 | Frontend Analysis Engine
   ============================================================ */

/* ---------- Constants & Thresholds ---------- */
const THRESHOLDS = {
    AI_PROBABILITY_HIGH: 0.65,
    AI_PROBABILITY_MEDIUM: 0.35,
    COMMENT_RATIO_WEIGHT: 0.15,
    NAMING_CONSISTENCY_WEIGHT: 0.12,
    ENTROPY_WEIGHT: 0.18,
    NESTING_WEIGHT: 0.15,
    AI_PATTERN_WEIGHT: 0.25,
    REPETITION_WEIGHT: 0.10,
    LENGTH_WEIGHT: 0.05,
    COMMENT_RATIO_AI_HIGH: 0.25,
    COMMENT_RATIO_AI_LOW: 0.05,
    ENTROPY_AI_HIGH: 4.0,
    ENTROPY_AI_LOW: 3.0,
    NESTING_AI_HIGH: 3,
    NESTING_AI_LOW: 6,
    SIMILARITY_THRESHOLD: 0.15,
    NAMING_CONSISTENCY_HIGH: 0.85,
    MIN_CODE_LENGTH: 10,
};

const AI_COMMENT_PATTERNS = [
    /\/\/\s*(TODO|FIXME|HACK|XXX|NOTE|OPTIMIZE|REVIEW|TEMP|CHANGED)/i,
    /\/\*\*\s*\n\s*\*\s*(TODO|FIXME|HACK|XXX|NOTE)/i,
    /#\s*(TODO|FIXME|HACK|XXX|NOTE|OPTIMIZE|REVIEW)/i,
    /<!--\s*(TODO|FIXME|HACK|XXX|NOTE)\s*-->/i,
    /\/\/\s+This\s+(function|method|class|block|code)\s+(will|is|takes|does|returns|checks|handles|processes)/i,
    /\/\/\s+Initialize\s+/i,
    /\/\/\s+Define\s+(the\s+)?(function|class|method|interface|schema)/i,
    /\/\/\s+Create\s+(a\s+)?(new\s+)?instance/i,
    /\/\/\s+Return\s+(the\s+)?(result|value|response|data)/i,
    /\/\/\s+Check\s+(if|whether)/i,
    /\/\/\s+Set\s+up\s+/i,
    /\/\/\s+Handle\s+(the\s+)?(case|error|request|response|event)/i,
    /\/\/\s+Get\s+(the\s+)?(current|first|next|last)/i,
    /#\s+This\s+(function|method|class|block|script)\s+(will|is|takes|does|returns)/i,
    /#\s+Initialize\s+/i,
    /#\s+Create\s+/i,
    /#\s+Return\s+/i,
    /#\s+Check\s+(if|whether)/i,
];

const LICENSE_PATTERNS = [
    { id: 'mit', name: 'MIT License', pattern: /MIT\s+License|permission\s+is\s+hereby\s+granted.*without\s+restriction/i },
    { id: 'apache2', name: 'Apache License 2.0', pattern: /Apache\s+License.*2\.0|Licensed\s+under\s+the\s+Apache\s+License/i },
    { id: 'gpl3', name: 'GNU GPL v3', pattern: /GNU\s+(General\s+)?Public\s+License.*3|GPL[\s-]?3/i },
    { id: 'gpl2', name: 'GNU GPL v2', pattern: /GNU\s+(General\s+)?Public\s+License.*2|GPL[\s-]?2/i },
    { id: 'bsd2', name: 'BSD 2-Clause', pattern: /BSD\s+2[\s-]Clause|Redistributions\s+of\s+source\s+code\s+must\s+retain/i },
    { id: 'bsd3', name: 'BSD 3-Clause', pattern: /BSD\s+3[\s-]Clause|Redistribution\s+and\s+use\s+in\s+source\s+and\s+binary/i },
    { id: 'lgpl', name: 'GNU LGPL', pattern: /LGPL|Lesser\s+(General\s+)?Public\s+License/i },
    { id: 'mpl2', name: 'Mozilla Public License 2.0', pattern: /Mozilla\s+Public\s+License/i },
    { id: 'unlicense', name: 'The Unlicense', pattern: /This\s+is\s+free\s+and\s+unencumbered\s+software|Unlicense/i },
    { id: 'cc0', name: 'CC0 1.0', pattern: /CC0\s+1\.0|Creative\s+Commons\s+CC0/i },
];

/* ---------- Utility Functions ---------- */

/**
 * Count lines in a code string.
 */
function countLines(code) {
    if (!code || !code.trim()) return 0;
    return code.split('\n').length;
}

/**
 * Count characters excluding whitespace.
 */
function countNonWhitespaceChars(code) {
    return code.replace(/\s/g, '').length;
}

/**
 * Check if code string is empty or too short.
 */
function isValidCode(code) {
    return code && code.trim().length >= THRESHOLDS.MIN_CODE_LENGTH;
}

/**
 * Clamp a number between 0 and 1.
 */
function clamp(value) {
    return Math.max(0, Math.min(1, value));
}

/**
 * Linear interpolation between two values.
 */
function lerp(a, b, t) {
    return a + (b - a) * Math.max(0, Math.min(1, t));
}

/* ============================================================
   CORE ANALYSIS FUNCTIONS
   ============================================================ */

/**
 * Calculate the ratio of comment lines to total code lines.
 * Supports # (Python, Ruby, Shell), // (JS, C, Java, Go, Rust),
 * slash-asterisk (multi-line), and HTML comments.
 */
function calculateCommentRatio(code) {
    const lines = code.split('\n');
    if (lines.length === 0) return 0;

    let commentLines = 0;
    let inBlockComment = false;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i].trim();

        if (!line) continue;

        // Handle block comments
        if (inBlockComment) {
            commentLines++;
            if (line.includes('*/') || line.includes('-->')) {
                inBlockComment = false;
            }
            continue;
        }

        // Single-line comments
        if (line.startsWith('//') ||
            line.startsWith('#') ||
            line.startsWith('<!--') ||
            line.startsWith('/*')) {
            commentLines++;
            if (line.startsWith('/*') && !line.includes('*/')) {
                inBlockComment = true;
            }
            continue;
        }

        // Block comment end on same line
        if (line.includes('*/') && !line.startsWith('/*')) {
            commentLines++;
            continue;
        }
    }

    const nonEmptyLines = lines.filter(l => l.trim().length > 0).length;
    return nonEmptyLines > 0 ? commentLines / nonEmptyLines : 0;
}

/**
 * Analyze naming style consistency.
 * Measures the ratio of snake_case to camelCase identifiers.
 * AI-generated code tends to be highly consistent in naming style.
 * Returns a score from 0–1 where higher = more consistent (AI-like).
 */
function calculateNamingConsistency(code) {
    // Extract potential identifiers via simple regex
    const snakeCase = (code.match(/[a-z]+_[a-z][a-zA-Z0-9_]*/g) || []).length;
    const camelCase = (code.match(/[a-z]+[A-Z][a-zA-Z0-9]*/g) || []).length;
    const upperSnake = (code.match(/[A-Z][A-Z0-9]+_[A-Z0-9_]+/g) || []).length;
    const pascalCase = (code.match(/[A-Z][a-z]+[A-Z][a-zA-Z0-9]*/g) || []).length;

    const total = snakeCase + camelCase + upperSnake + pascalCase;
    if (total < 2) return 0.5; // not enough identifiers to judge

    // Calculate dominant style ratio
    const maxStyle = Math.max(snakeCase, camelCase, upperSnake, pascalCase);
    const consistency = maxStyle / total;

    // AI code tends to be very consistent (>85% same style)
    // but also penalize perfect consistency (100% is suspicious)
    if (consistency > 0.98) return 0.92;
    if (consistency > 0.90) return 0.82;
    if (consistency > 0.80) return 0.65;
    if (consistency > 0.65) return 0.45;
    return 0.25;
}

/**
 * Calculate Shannon entropy of the code.
 * AI-generated code often has lower entropy (more predictable patterns).
 * Human code tends to have higher entropy (more varied naming, patterns).
 */
function calculateEntropy(code) {
    if (!code || code.length === 0) return 0;

    // Analyze character distribution
    const chars = {};
    for (let i = 0; i < code.length; i++) {
        const c = code[i];
        chars[c] = (chars[c] || 0) + 1;
    }

    const len = code.length;
    let entropy = 0;
    for (const ch in chars) {
        const p = chars[ch] / len;
        if (p > 0) {
            entropy -= p * Math.log2(p);
        }
    }

    // Normalize: typical code entropy ranges from ~3.5 to ~5.5
    // Lower entropy (< 4.0) suggests AI
    // Higher entropy (> 4.5) suggests human
    const normalized = (entropy - 2.5) / 3.0;
    return clamp(normalized);
}

/**
 * Measure maximum nesting depth in the code.
 * AI code tends to have shallower nesting (typically ≤3 levels).
 * Human code often has deeper nesting due to complex logic.
 */
function measureNestingDepth(code) {
    const lines = code.split('\n');
    let maxDepth = 0;
    let currentDepth = 0;
    let inString = false;
    let stringChar = null;

    for (let i = 0; i < lines.length; i++) {
        const line = lines[i];
        let stripped = '';
        for (let j = 0; j < line.length; j++) {
            const ch = line[j];
            if (inString) {
                if (ch === '\\') {
                    j++; // skip escaped char
                    continue;
                }
                if (ch === stringChar) {
                    inString = false;
                }
                continue;
            }
            if (ch === '"' || ch === "'" || ch === '`') {
                inString = true;
                stringChar = ch;
                continue;
            }
            stripped += ch;
        }

        // Count braces and parentheses (not in strings)
        const openers = (stripped.match(/[{([\[]/g) || []).length;
        const closers = (stripped.match(/[})\]\]]/g) || []).length;

        // Also count indentation-based nesting (Python, etc.)
        const indentMatch = line.match(/^\s*/);
        const indentLevel = indentMatch ? Math.floor(indentMatch[0].length / 4) : 0;

        currentDepth += openers - closers;
        maxDepth = Math.max(maxDepth, currentDepth + Math.floor(indentLevel / 2));

        // Prevent unreasonable values
        if (maxDepth > 50) break;
    }

    // Normalize: shallow nesting (<3) suggests AI, deeper (>5) suggests human
    if (maxDepth <= 2) return 0.85;
    if (maxDepth <= 3) return 0.70;
    if (maxDepth <= 4) return 0.50;
    if (maxDepth <= 6) return 0.35;
    if (maxDepth <= 8) return 0.20;
    return 0.10;
}

/**
 * Detect patterns commonly found in AI-generated code.
 * Returns a score from 0–1 where higher = more AI-like.
 */
function detectAIPatterns(code) {
    if (!code || code.length === 0) return 0;

    let matchCount = 0;
    for (const pattern of AI_COMMENT_PATTERNS) {
        if (pattern.test(code)) {
            matchCount++;
        }
    }

    // Check for AI-specific patterns
    // 1. Very detailed step-by-step comments
    const stepPattern = /\b(Step\s+\d+|步骤\s*\d+)\b/gi;
    const hasStepComments = stepPattern.test(code) ? 1 : 0;

    // 2. Overly descriptive docstrings that explain obvious things
    const obviousComments = (code.match(/\/\/\s+(This is a|This function|This class|This method)\s+/gi) || []).length;
    const obviousScore = Math.min(obviousComments / 5, 1);

    // 3. Consistent trailing comments on many lines
    const trailingComments = (code.match(/\/\/\s+\w+.*$/gm) || []).length;
    const totalLines = code.split('\n').length;
    const trailingRatio = totalLines > 0 ? trailingComments / totalLines : 0;

    // 4. Code that has very consistent spacing (every line block separated by blank line)
    const blankLineSeparation = (code.match(/\n\n\n/g) || []).length;
    const separationScore = Math.min(blankLineSeparation / 3, 1);

    // Weighted combination
    const patternScore = Math.min(matchCount / 8, 1);
    const score = patternScore * 0.4 + hasStepComments * 0.15 + obviousScore * 0.2 +
                  Math.min(trailingRatio * 3, 1) * 0.15 + separationScore * 0.1;

    return clamp(score);
}

/**
 * Measure code repetition.
 * AI code sometimes has repetitive patterns (similar line structures).
 */
function measureRepetition(code) {
    const lines = code.split('\n').filter(l => l.trim().length > 0);
    if (lines.length < 5) return 0.5;

    // Check for repeated identical lines
    const lineCounts = {};
    for (const line of lines) {
        const trimmed = line.trim();
        if (trimmed.length > 5) { // ignore very short lines
            lineCounts[trimmed] = (lineCounts[trimmed] || 0) + 1;
        }
    }

    let duplicateLines = 0;
    let totalGrouped = 0;
    for (const lc in lineCounts) {
        if (lineCounts[lc] > 1) {
            duplicateLines += lineCounts[lc];
        }
        totalGrouped += lineCounts[lc];
    }

    const duplicateRatio = totalGrouped > 0 ? duplicateLines / totalGrouped : 0;

    // Check for pattern repetition (e.g., similar variable assignments)
    const assignmentPattern = /^\s*(let|const|var|int|float|string|var\s)\s+\w+\s*=\s*/gm;
    const assignments = (code.match(assignmentPattern) || []).length;
    const assignmentDensity = lines.length > 0 ? assignments / lines.length : 0;

    // High repetition of identical lines suggests AI boilerplate
    // Very high assignment density also suggests AI
    const score = duplicateRatio * 0.6 + Math.min(assignmentDensity * 2, 1) * 0.4;
    return clamp(score);
}

/**
 * Analyze code length/verbosity patterns.
 * AI code tends to be more verbose (longer lines, more explanatory).
 */
function measureVerbosity(code) {
    const lines = code.split('\n').filter(l => l.trim().length > 0);
    if (lines.length === 0) return 0.5;

    const avgLineLength = lines.reduce((sum, l) => sum + l.length, 0) / lines.length;

    // AI code often has more consistent line lengths
    const variances = lines.map(l => Math.pow(l.length - avgLineLength, 2));
    const stdDev = Math.sqrt(variances.reduce((s, v) => s + v, 0) / variances.length);
    const cv = avgLineLength > 0 ? stdDev / avgLineLength : 0;

    // Low coefficient of variation = very consistent line lengths = AI-like
    // High avg line length > 40 also suggests AI (more verbose)
    const lengthScore = avgLineLength > 45 ? 0.7 : avgLineLength > 35 ? 0.5 : 0.3;

    // CV < 0.5 is very consistent
    const consistencyScore = cv < 0.4 ? 0.8 : cv < 0.6 ? 0.5 : cv < 0.8 ? 0.3 : 0.1;

    return clamp(lengthScore * 0.5 + consistencyScore * 0.5);
}

/**
 * Calculate overall AI probability based on weighted feature combination.
 */
function calculateAIProbability(code) {
    if (!isValidCode(code)) return 0;

    const commentRatio = calculateCommentRatio(code);
    const namingConsistency = calculateNamingConsistency(code);
    const entropy = calculateEntropy(code);
    const nestingDepth = measureNestingDepth(code);
    const aiPatterns = detectAIPatterns(code);
    const repetition = measureRepetition(code);
    const verbosity = measureVerbosity(code);

    // Weighted combination
    const probability =
        (commentRatio > THRESHOLDS.COMMENT_RATIO_AI_HIGH
            ? commentRatio * THRESHOLDS.COMMENT_RATIO_WEIGHT
            : (commentRatio / THRESHOLDS.COMMENT_RATIO_AI_HIGH) * THRESHOLDS.COMMENT_RATIO_WEIGHT * 0.5) +
        namingConsistency * THRESHOLDS.NAMING_CONSISTENCY_WEIGHT +
        (entropy < 0.5 ? (0.5 - entropy) * 2 * THRESHOLDS.ENTROPY_WEIGHT
                      : (1 - entropy) * THRESHOLDS.ENTROPY_WEIGHT * 0.5) +
        nestingDepth * THRESHOLDS.NESTING_WEIGHT +
        aiPatterns * THRESHOLDS.AI_PATTERN_WEIGHT +
        repetition * THRESHOLDS.REPETITION_WEIGHT +
        verbosity * THRESHOLDS.LENGTH_WEIGHT;

    return clamp(probability);
}

/**
 * Determine confidence level based on how decisive the factors are.
 */
function getConfidenceLevel(code) {
    const prob = calculateAIProbability(code);
    const factors = [
        calculateCommentRatio(code),
        calculateNamingConsistency(code),
        calculateEntropy(code),
        measureNestingDepth(code),
        detectAIPatterns(code),
        measureRepetition(code),
    ];

    // High confidence when factors strongly agree
    const mean = factors.reduce((s, f) => s + f, 0) / factors.length;
    const variance = factors.reduce((s, f) => s + Math.pow(f - mean, 2), 0) / factors.length;
    const stdDev = Math.sqrt(variance);

    // Low std dev means factors agree → higher confidence
    const agreementScore = 1 - Math.min(stdDev * 2, 1);

    // Also confidence is higher when probability is far from 0.5
    const distanceFromRandom = Math.abs(prob - 0.5) * 2;

    const confidence = agreementScore * 0.5 + distanceFromRandom * 0.5;

    if (confidence > 0.7) return '高';
    if (confidence > 0.4) return '中';
    return '低';
}

/**
 * Get risk level string based on AI probability.
 */
function getRiskLevel(code) {
    const prob = calculateAIProbability(code);
    if (prob >= THRESHOLDS.AI_PROBABILITY_HIGH) return 'high';
    if (prob >= THRESHOLDS.AI_PROBABILITY_MEDIUM) return 'medium';
    return 'low';
}

function getRiskLabel(level) {
    const labels = { low: '低风险', medium: '中风险', high: '高风险' };
    return labels[level] || level;
}

/**
 * Get overall verdict based on probability.
 */
function getVerdict(prob) {
    if (prob >= 0.75) return '疑似AI生成';
    if (prob >= 0.55) return '可能AI生成';
    if (prob >= 0.35) return '无法确定';
    if (prob >= 0.15) return '可能人工编写';
    return '疑似人工编写';
}

/**
 * Generate a human-readable summary of the analysis.
 */
function generateSummary(code) {
    const prob = calculateAIProbability(code);
    const lines = countLines(code);
    const verdict = getVerdict(prob);
    const confidence = getConfidenceLevel(code);

    let detail = '';
    if (prob >= 0.7) {
        detail = '代码呈现出明显的AI生成特征：注释格式高度统一，命名风格一致，代码结构规整。';
    } else if (prob >= 0.4) {
        detail = '代码特征不够明确，既有人工编写的多样性特征，也包含部分AI生成的模式化特征。';
    } else {
        detail = '代码呈现出典型的人工编写特征：命名风格多样，嵌套层次自然，注释风格个性化。';
    }

    return {
        verdict: verdict,
        confidence: confidence,
        lines: lines,
        detail: detail,
        probability: prob,
    };
}

/**
 * Analyze individual AI detection factors.
 */
function analyzeFactors(code) {
    const commentRatio = calculateCommentRatio(code);
    const namingConsistency = calculateNamingConsistency(code);
    const entropy = calculateEntropy(code);
    const nestingDepth = measureNestingDepth(code);
    const aiPatterns = detectAIPatterns(code);
    const repetition = measureRepetition(code);

    // Determine significance of each factor
    const factorList = [];

    const commentScore = commentRatio > THRESHOLDS.COMMENT_RATIO_AI_HIGH
        ? Math.min(commentRatio / 0.5, 1) * 100
        : (commentRatio / THRESHOLDS.COMMENT_RATIO_AI_HIGH) * 50;
    factorList.push({
        name: '注释密度',
        key: 'commentRatio',
        value: (commentRatio * 100).toFixed(1) + '%',
        score: Math.round(commentScore),
        description: commentRatio > 0.3 ? '注释比例偏高，AI倾向于过度注释' : '注释比例正常',
    });

    const namingScore = namingConsistency * 100;
    factorList.push({
        name: '命名一致性',
        key: 'namingConsistency',
        value: (namingConsistency * 100).toFixed(0) + '%',
        score: Math.round(namingScore),
        description: namingConsistency > 0.8 ? '命名风格高度统一，AI典型特征' : '命名风格自然',
    });

    const entropyScore = entropy < 0.4 ? (0.4 - entropy) * 250 : (1 - entropy) * 100;
    factorList.push({
        name: '信息熵分析',
        key: 'entropy',
        value: entropy < 0.5 ? '偏低' : entropy < 0.7 ? '正常' : '偏高',
        score: Math.round(clamp(entropyScore) * 100),
        description: entropy < 0.5 ? '代码熵值偏低，模式规整，疑似AI生成' : '代码熵值正常',
    });

    const nestingScore = nestingDepth * 100;
    factorList.push({
        name: '嵌套深度',
        key: 'nestingDepth',
        value: nestingDepth > 0.6 ? '较浅' : nestingDepth > 0.3 ? '适中' : '较深',
        score: Math.round(nestingScore),
        description: nestingDepth > 0.6 ? '嵌套深度较浅，AI倾向于扁平结构' : '嵌套深度正常',
    });

    const patternScore = Math.round(aiPatterns * 100);
    factorList.push({
        name: 'AI模式匹配',
        key: 'aiPatterns',
        value: aiPatterns > 0.3 ? '检测到' : '未检测到',
        score: patternScore,
        description: aiPatterns > 0.3 ? '检测到AI常见注释模板和模式' : '未检测到明显AI模板模式',
    });

    const repScore = Math.round(repetition * 100);
    factorList.push({
        name: '代码重复度',
        key: 'repetition',
        value: (repetition * 100).toFixed(0) + '%',
        score: repScore,
        description: repetition > 0.4 ? '代码重复度较高，存在AI批量生成特征' : '代码重复度正常',
    });

    return factorList;
}

/**
 * Detect open source license from code.
 */
function detectLicense(code) {
    if (!code || code.length === 0) return null;

    // Check first 100 lines (license headers are at the top)
    const lines = code.split('\n');
    const headerArea = lines.slice(0, Math.min(80, lines.length)).join('\n');

    for (const license of LICENSE_PATTERNS) {
        if (license.pattern.test(headerArea)) {
            return { id: license.id, name: license.name };
        }
    }

    return null;
}

/**
 * Get risk level for a given license.
 */
function getLicenseRisk(license) {
    if (!license) return 'low';

    const riskMap = {
        'gpl3': 'high',
        'gpl2': 'high',
        'lgpl': 'medium',
        'mpl2': 'medium',
        'apache2': 'low',
        'mit': 'low',
        'bsd2': 'low',
        'bsd3': 'low',
        'unlicense': 'low',
        'cc0': 'low',
    };

    return riskMap[license.id] || 'medium';
}

/**
 * Get risk score (0–1) for license.
 */
function getLicenseRiskScore(license) {
    if (!license) return 0;
    const scoreMap = {
        'gpl3': 0.85,
        'gpl2': 0.80,
        'lgpl': 0.55,
        'mpl2': 0.50,
        'apache2': 0.25,
        'mit': 0.15,
        'bsd2': 0.15,
        'bsd3': 0.15,
        'unlicense': 0.10,
        'cc0': 0.10,
    };
    return scoreMap[license.id] || 0.5;
}

/**
 * Find similar code snippets (basic implementation).
 * Analyzes structural similarity using n-gram fingerprints.
 */
function findSimilarCode(code) {
    if (!isValidCode(code)) return [];

    const matches = [];
    const lines = code.split('\n').filter(l => l.trim().length > 0);

    // Build character n-gram fingerprint of the code
    const chars = code.replace(/\s/g, '').toLowerCase();
    const ngrams = {};
    for (let i = 0; i <= chars.length - 5; i++) {
        const ngram = chars.substring(i, i + 5);
        ngrams[ngram] = (ngrams[ngram] || 0) + 1;
    }

    // Known open source code patterns (simplified signatures)
    const knownPatterns = [
        {
            name: 'requests.get()',
            pattern: /requests\.(get|post|put|delete)\s*\(/g,
            weight: 0.3,
        },
        {
            name: 'Flask route decorator',
            pattern: /@app\.route\s*\(/g,
            weight: 0.25,
        },
        {
            name: 'Django models.Model',
            pattern: /models\.Model|models\.\w+Field/g,
            weight: 0.25,
        },
        {
            name: 'numpy.ndarray',
            pattern: /np\.array|numpy\.array|np\.zeros|np\.ones/g,
            weight: 0.2,
        },
        {
            name: 'pandas.DataFrame',
            pattern: /pd\.DataFrame|pandas\.DataFrame|pd\.read_csv/g,
            weight: 0.2,
        },
        {
            name: 'argparse boilerplate',
            pattern: /argparse\.ArgumentParser|parser\.add_argument/g,
            weight: 0.25,
        },
        {
            name: 'logging pattern',
            pattern: /logging\.(getLogger|basicConfig|info|debug|error)/g,
            weight: 0.2,
        },
        {
            name: 'try-except pattern',
            pattern: /except\s+\w+\s+as\s+\w+/g,
            weight: 0.15,
        },
        {
            name: 'class __init__ method',
            pattern: /def\s+__init__\s*\(self/g,
            weight: 0.15,
        },
        {
            name: 'main guard pattern',
            pattern: /if\s+__name__\s*==\s*['"]__main__['"]/g,
            weight: 0.1,
        },
    ];

    for (const kp of knownPatterns) {
        const count = (code.match(kp.pattern) || []).length;
        if (count > 0) {
            // Calculate similarity based on density of pattern usage
            const density = count / Math.max(lines.length, 10);
            const similarity = Math.min(kp.weight * density * 5, 0.95);

            if (similarity >= THRESHOLDS.SIMILARITY_THRESHOLD) {
                matches.push({
                    name: kp.name,
                    similarity: similarity,
                    occurrences: count,
                    source: '已知开源模式',
                });
            }
        }
    }

    // Sort by similarity descending
    matches.sort((a, b) => b.similarity - a.similarity);

    // Limit to top matches
    return matches.slice(0, 8);
}

/**
 * Calculate overall open source similarity score (0–1).
 */
function calculateOSSScore(code) {
    const matches = findSimilarCode(code);
    if (matches.length === 0) return 0;

    // Aggregate similarity scores, with diminishing returns for many matches
    const topScore = matches[0] ? matches[0].similarity : 0;
    const totalScore = matches.reduce((s, m) => s + m.similarity, 0);
    const avgScore = totalScore / matches.length;

    // Weighted: top match matters most, but multiple matches increase confidence
    return clamp(topScore * 0.6 + (avgScore * Math.min(matches.length / 3, 1)) * 0.4);
}

/* ============================================================
   MAIN ANALYSIS ENTRY POINT
   ============================================================ */

function analyzeCode(code) {
    const aiProbability = calculateAIProbability(code);
    const riskLevel = getRiskLevel(code);
    const summary = generateSummary(code);
    const ossMatches = findSimilarCode(code);
    const ossScore = calculateOSSScore(code);
    const license = detectLicense(code);

    return {
        overall: {
            aiProbability: aiProbability,
            riskLevel: riskLevel,
            summary: summary,
        },
        aiAnalysis: {
            probability: aiProbability,
            confidence: getConfidenceLevel(code),
            factors: analyzeFactors(code),
        },
        openSource: {
            matches: ossMatches,
            totalMatches: ossMatches.length,
            score: ossScore,
        },
        license: {
            detected: license,
            risk: getLicenseRisk(license),
            riskScore: getLicenseRiskScore(license),
            compatibility: license ? '兼容' : 'N/A',
        },
    };
}

/* ============================================================
   UI RENDERING FUNCTIONS
   ============================================================ */

/**
 * Render a circular progress indicator using conic-gradient.
 */
function renderCircularProgress(element, percentage) {
    const pct = clamp(percentage) * 100;
    const color = pct >= 65 ? '#ff5252' : pct >= 35 ? '#ffab00' : '#00e676';
    const bgColor = pct >= 65 ? 'rgba(255,82,82,0.15)' : pct >= 35 ? 'rgba(255,171,0,0.15)' : 'rgba(0,230,118,0.15)';

    element.style.background = `conic-gradient(${color} 0% ${pct}%, ${bgColor} ${pct}% 100%)`;
    element.style.transition = 'background 0.8s ease';

    const valueEl = element.querySelector('.progress-value');
    if (valueEl) {
        valueEl.textContent = Math.round(pct) + '%';
        valueEl.style.color = color;
    }
}

/**
 * Render the radar chart using CSS clip-path polygon.
 */
function renderRadarChart(element, factors) {
    if (!element || !factors || factors.length === 0) return;

    // Clear previous
    element.innerHTML = '';

    // Create rings
    const ringLevels = [0.2, 0.4, 0.6, 0.8, 1.0];
    for (const level of ringLevels) {
        const ring = document.createElement('div');
        ring.className = 'radar-chart-rings';
        const inset = (1 - level) * 50;
        ring.style.cssText = `position:absolute;inset:${inset}%;border-radius:50%;border:1px solid rgba(108,99,255,0.08);pointer-events:none;`;
        element.appendChild(ring);
    }

    // Draw axes
    const numAxes = Math.min(factors.length, 6);
    const angleStep = (2 * Math.PI) / numAxes;
    const center = 90;
    const radius = 80;

    for (let i = 0; i < numAxes; i++) {
        const angle = -Math.PI / 2 + i * angleStep;
        const x = center + radius * Math.cos(angle);
        const y = center + radius * Math.sin(angle);

        const axis = document.createElement('div');
        axis.style.cssText = `
            position:absolute;
            left:${center}px;
            top:${center}px;
            width:${Math.sqrt(Math.pow(x - center, 2) + Math.pow(y - center, 2))}px;
            height:1px;
            background:rgba(108,99,255,0.1);
            transform-origin:0 0;
            transform:rotate(${(Math.atan2(y - center, x - center) * 180 / Math.PI)}deg);
            pointer-events:none;
        `;
        element.appendChild(axis);
    }

    // Calculate polygon points for data
    const dataValues = factors.slice(0, numAxes).map(f => clamp(f.score / 100));
    const points = [];
    for (let i = 0; i < numAxes; i++) {
        const angle = -Math.PI / 2 + i * angleStep;
        const r = dataValues[i] * radius;
        const x = center + r * Math.cos(angle);
        const y = center + r * Math.sin(angle);
        points.push(`${x}px ${y}px`);
    }

    // Create the filled polygon
    const polygon = document.createElement('div');
    polygon.className = 'radar-chart-polygon-fill';
    polygon.style.clipPath = `polygon(${points.join(', ')})`;
    element.appendChild(polygon);

    // Create the outline polygon
    const outline = document.createElement('div');
    outline.className = 'radar-chart-polygon';
    outline.style.clipPath = `polygon(${points.join(', ')})`;
    element.appendChild(outline);

    // Add axis labels
    const factorNames = factors.slice(0, numAxes).map(f => f.name.replace('分析', '').replace('匹配', '').replace('深度', ''));
    for (let i = 0; i < numAxes; i++) {
        const angle = -Math.PI / 2 + i * angleStep;
        const labelRadius = radius + 16;
        const x = center + labelRadius * Math.cos(angle);
        const y = center + labelRadius * Math.sin(angle);

        const label = document.createElement('span');
        label.textContent = factorNames[i].substring(0, 3);
        label.style.cssText = `
            position:absolute;
            left:${x}px;
            top:${y}px;
            transform:translate(-50%,-50%);
            font-size:0.65rem;
            color:#a0a0b8;
            white-space:nowrap;
            pointer-events:none;
        `;
        element.appendChild(label);
    }
}

/**
 * Render a list of analysis factors with progress bars.
 */
function renderFactors(element, factors) {
    if (!element || !factors) return;
    element.innerHTML = '';

    for (const factor of factors) {
        const item = document.createElement('div');
        item.className = 'factor-item';

        const header = document.createElement('div');
        header.className = 'factor-header';

        const name = document.createElement('span');
        name.className = 'factor-name';
        name.textContent = factor.name;

        const value = document.createElement('span');
        value.className = 'factor-value';
        value.textContent = factor.value;

        header.appendChild(name);
        header.appendChild(value);

        const bar = document.createElement('div');
        bar.className = 'factor-bar';

        const fill = document.createElement('div');
        fill.className = 'factor-bar-fill';
        const score = clamp(factor.score / 100);
        if (score >= 0.65) fill.classList.add('high');
        else if (score >= 0.35) fill.classList.add('medium');
        else fill.classList.add('low');
        fill.style.width = '0%';
        bar.appendChild(fill);

        item.appendChild(header);
        item.appendChild(bar);
        element.appendChild(item);

        // Animate bar width after render
        requestAnimationFrame(() => {
            requestAnimationFrame(() => {
                fill.style.width = Math.round(score * 100) + '%';
            });
        });
    }
}

/**
 * Render OSS match results.
 */
function renderOSSMatches(element, matches) {
    if (!element) return;
    element.innerHTML = '';

    if (!matches || matches.length === 0) {
        element.innerHTML = '<p class="empty-state">未检测到明显匹配。</p>';
        return;
    }

    for (const match of matches) {
        const item = document.createElement('div');
        item.className = 'match-item';

        const name = document.createElement('span');
        name.className = 'match-name';
        name.textContent = match.name;

        const score = document.createElement('span');
        score.className = 'match-score';
        score.textContent = Math.round(match.similarity * 100) + '%';

        const pct = document.createElement('span');
        pct.className = 'match-percent';
        pct.textContent = match.source;

        item.appendChild(name);
        item.appendChild(score);
        item.appendChild(pct);
        element.appendChild(item);
    }
}

/**
 * Render license information section.
 */
function renderLicenseInfo(element, license, risk) {
    if (!element) return;
    element.innerHTML = '';

    if (!license) {
        element.innerHTML = `
            <p class="empty-state">未检测到许可证信息。</p>
            <div class="license-detail">
                <span class="license-detail-key">检测状态</span>
                <span class="license-detail-val">未发现</span>
            </div>
            <div class="license-detail">
                <span class="license-detail-key">建议</span>
                <span class="license-detail-val" style="color:#ffab00;">添加 SPDX 许可证头</span>
            </div>
        `;
        return;
    }

    const riskColors = { low: '#00e676', medium: '#ffab00', high: '#ff5252' };
    const riskLabels = { low: '低风险', medium: '中风险', high: '高风险' };

    element.innerHTML = `
        <div class="license-name">${license.name}</div>
        <div class="license-detail">
            <span class="license-detail-key">许可证 ID</span>
            <span class="license-detail-val">${license.id.toUpperCase()}</span>
        </div>
        <div class="license-detail">
            <span class="license-detail-key">合规风险</span>
            <span class="license-detail-val" style="color:${riskColors[risk] || '#a0a0b8'};">${riskLabels[risk] || risk}</span>
        </div>
        <div class="license-detail">
            <span class="license-detail-key">兼容性</span>
            <span class="license-detail-val">${risk === 'low' ? '兼容性良好' : '需注意使用限制'}</span>
        </div>
    `;
}

/**
 * Render all results into the page.
 */
function renderResults(results) {
    // Show results section
    const resultsSection = document.getElementById('resultsSection');
    resultsSection.style.display = 'block';
    resultsSection.style.animation = 'none';
    requestAnimationFrame(() => {
        resultsSection.style.animation = 'fadeInUp 0.5s ease';
    });

    const { overall, aiAnalysis, openSource, license } = results;

    // --- Overall card ---
    const progressRing = document.getElementById('progressRing');
    renderCircularProgress(progressRing, overall.aiProbability);

    const riskBadge = document.getElementById('riskBadge');
    riskBadge.textContent = getRiskLabel(overall.riskLevel);
    riskBadge.className = 'risk-badge ' + overall.riskLevel;

    const summaryText = document.querySelector('.summary-text');
    summaryText.textContent = overall.summary.detail;

    document.getElementById('summaryVerdict').textContent = overall.summary.verdict;
    document.getElementById('summaryConfidence').textContent = overall.summary.confidence;
    document.getElementById('summaryLines').textContent = overall.summary.lines + ' 行';

    // --- AI Detection card ---
    const aiScoreEl = document.getElementById('aiScore');
    aiScoreEl.textContent = Math.round(aiAnalysis.probability * 100) + '%';
    aiScoreEl.style.color = aiAnalysis.probability >= 0.65 ? '#ff5252' : aiAnalysis.probability >= 0.35 ? '#ffab00' : '#00e676';

    // Radar chart
    const radarChart = document.getElementById('radarChart');
    renderRadarChart(radarChart, aiAnalysis.factors);

    // AI factors
    const aiFactorsEl = document.getElementById('aiFactors');
    renderFactors(aiFactorsEl, aiAnalysis.factors);

    // --- Open Source card ---
    const ossScoreEl = document.getElementById('ossScore');
    ossScoreEl.textContent = Math.round(openSource.score * 100) + '%';

    const ossMatchesEl = document.getElementById('ossMatches');
    renderOSSMatches(ossMatchesEl, openSource.matches);

    // --- License card ---
    const licenseScoreEl = document.getElementById('licenseScore');
    if (license.detected) {
        licenseScoreEl.textContent = license.compatibility;
        licenseScoreEl.style.color = license.risk === 'low' ? '#00e676' : license.risk === 'medium' ? '#ffab00' : '#ff5252';
    } else {
        licenseScoreEl.textContent = '未检测';
        licenseScoreEl.style.color = '#a0a0b8';
    }

    const licenseInfoEl = document.getElementById('licenseInfo');
    renderLicenseInfo(licenseInfoEl, license.detected, license.risk);

    // --- Detail grid ---
    const detailGrid = document.getElementById('detailGrid');
    detailGrid.innerHTML = '';

    const details = [
        { key: '注释比例', val: (calculateCommentRatio(document.getElementById('codeInput').value) * 100).toFixed(1) + '%' },
        { key: '命名一致性', val: (calculateNamingConsistency(document.getElementById('codeInput').value) * 100).toFixed(0) + '%' },
        { key: '嵌套深度指数', val: (measureNestingDepth(document.getElementById('codeInput').value) * 100).toFixed(0) + '%' },
        { key: 'AI模式匹配', val: (detectAIPatterns(document.getElementById('codeInput').value) * 100).toFixed(0) + '%' },
        { key: '信息熵', val: document.getElementById('codeInput').value ? calculateEntropy(document.getElementById('codeInput').value).toFixed(3) : '0' },
        { key: '代码重复度', val: (measureRepetition(document.getElementById('codeInput').value) * 100).toFixed(0) + '%' },
        { key: '开源匹配数', val: String(openSource.totalMatches) },
        { key: '风险等级', val: getRiskLabel(overall.riskLevel) },
    ];

    for (const detail of details) {
        const item = document.createElement('div');
        item.className = 'detail-item';
        item.innerHTML = `
            <span class="detail-key">${detail.key}</span>
            <span class="detail-val">${detail.val}</span>
        `;
        detailGrid.appendChild(item);
    }

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

/**
 * Show toast notification.
 */
function showToast(message, type) {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = 'toast' + (type ? ' ' + type : '');
    toast.textContent = message;
    container.appendChild(toast);

    setTimeout(() => {
        toast.classList.add('toast-exit');
        setTimeout(() => {
            if (toast.parentNode) toast.parentNode.removeChild(toast);
        }, 250);
    }, 3000);
}

/* ============================================================
   LOADING OVERLAY
   ============================================================ */

function showLoading() {
    const overlay = document.getElementById('loadingOverlay');
    overlay.style.display = 'flex';
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    overlay.style.display = 'none';
}

/* ============================================================
   INITIALIZATION & EVENT HANDLING
   ============================================================ */

function init() {
    const codeInput = document.getElementById('codeInput');
    const analyzeBtn = document.getElementById('analyzeBtn');
    const clearBtn = document.getElementById('clearBtn');
    const charCount = document.getElementById('charCount');
    const lineCount = document.getElementById('lineCount');

    /**
     * Update character/line counters.
     */
    function updateStats() {
        const code = codeInput.value;
        const chars = code.length;
        const lines = countLines(code);
        charCount.textContent = chars.toLocaleString() + ' 字符';
        lineCount.textContent = lines.toLocaleString() + ' 行';
    }

    /**
     * Run the full analysis pipeline.
     */
    function runAnalysis() {
        const code = codeInput.value;

        if (!code || !code.trim()) {
            showToast('请先粘贴代码再进行分析', 'warning');
            codeInput.focus();
            return;
        }

        if (!isValidCode(code)) {
            showToast('代码太短，至少需要 ' + THRESHOLDS.MIN_CODE_LENGTH + ' 个字符', 'warning');
            codeInput.focus();
            return;
        }

        showLoading();

        // Simulate analysis delay for UX (real work happens synchronously)
        setTimeout(() => {
            try {
                const results = analyzeCode(code);
                renderResults(results);
                hideLoading();
                showToast('分析完成', 'success');
            } catch (err) {
                console.error('Analysis error:', err);
                hideLoading();
                showToast('分析过程中发生错误，请重试', 'error');
            }
        }, 600);
    }

    /**
     * Clear the input.
     */
    function clearInput() {
        codeInput.value = '';
        updateStats();

        const resultsSection = document.getElementById('resultsSection');
        resultsSection.style.display = 'none';

        codeInput.focus();
    }

    // --- Event listeners ---

    // Analyze button
    analyzeBtn.addEventListener('click', runAnalysis);

    // Clear button
    clearBtn.addEventListener('click', clearInput);

    // Input statistics updates
    codeInput.addEventListener('input', updateStats);

    // Keyboard shortcut: Ctrl+Enter
    codeInput.addEventListener('keydown', function (e) {
        if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
            e.preventDefault();
            runAnalysis();
        }
    });

    // Tab support in textarea (insert spaces instead of jumping focus)
    codeInput.addEventListener('keydown', function (e) {
        if (e.key === 'Tab') {
            e.preventDefault();
            const start = this.selectionStart;
            const end = this.selectionEnd;
            this.value = this.value.substring(0, start) + '    ' + this.value.substring(end);
            this.selectionStart = this.selectionEnd = start + 4;
            updateStats();
        }
    });

    // Update stats on load
    updateStats();

    // Auto-focus textarea
    codeInput.focus();

    console.log('CodeTrace initialized');
    console.log(`Thresholds: minCodeLength=${THRESHOLDS.MIN_CODE_LENGTH}, aiHigh=${THRESHOLDS.AI_PROBABILITY_HIGH}`);
}

// Wait for DOM to be ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
