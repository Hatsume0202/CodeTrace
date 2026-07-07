# CodeTrace Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development to implement this plan. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Build a complete code provenance detection tool with Python core, frontend demo, technical charts, and documentation.

**Architecture:** Three independent subsystems (core library, frontend, charts) + integration through structured JSON output.

**Tech Stack:** Python 3 stdlib only (core), HTML+CSS+JS (frontend), matplotlib+graphviz (charts)

## Global Constraints

- Zero external ML dependencies (no scikit-learn, no PyTorch, no TensorFlow)
- All functions fully implemented — no stub, placeholder, TODO, or TBD
- Pure Python statistical features only
- Chinese UI for frontend demo
- Noto Sans CJK SC font for all charts

---

### Task 1: Python Core Library — Feature Extraction (features.py + patterns.py)

**Files:**
- Create: `codedetect/__init__.py`
- Create: `codedetect/features.py`
- Create: `codedetect/patterns.py`

**Interfaces:**
- Consumes: raw Python source code string
- Produces: `Features` dataclass with all extracted features; `AI_PATTERNS` dict for pattern matching

- [ ] **Step 1: Create `codedetect/__init__.py`** with public API exports
- [ ] **Step 2: Create `codedetect/patterns.py`** with AI pattern definitions (comment templates, naming patterns, code structures)
- [ ] **Step 3: Create `codedetect/features.py`** with all 6 feature categories: comment, naming, entropy, structural, type/exception, repetition

### Task 2: Python Core Library — Detection Modules (ai_detector.py + similarity.py + license_checker.py + analyzer.py)

**Files:**
- Create: `codedetect/ai_detector.py`
- Create: `codedetect/similarity.py`
- Create: `codedetect/license_checker.py`
- Create: `codedetect/analyzer.py`

**Interfaces:**
- Consumes: Features from Task 1, AI_PATTERNS from Task 1
- Produces: Complete analysis JSON structure

- [ ] **Step 1: Create `codedetect/ai_detector.py`** with weighted scoring system
- [ ] **Step 2: Create `codedetect/similarity.py`** with AST hash, n-gram, Jaccard, Levenshtein, TF-IDF + built-in code database
- [ ] **Step 3: Create `codedetect/license_checker.py`** with license header detection, SPDX, compatibility matrix
- [ ] **Step 4: Create `codedetect/analyzer.py`** with unified analysis entry point

### Task 3: Unit Tests

**Files:**
- Create: `tests/test_features.py`
- Create: `tests/test_ai_detector.py`
- Create: `tests/test_similarity.py`
- Create: `tests/test_license_checker.py`
- Create: `tests/test_analyzer.py`

- [ ] **Step 1-5: Write and run tests for each module**

### Task 4: Frontend Demo

**Files:**
- Create: `frontend/index.html`
- Create: `frontend/style.css`
- Create: `frontend/app.js`

- [ ] **Step 1: Create `index.html`** with modern layout, text input, result area
- [ ] **Step 2: Create `style.css`** with dark theme, card design, animations
- [ ] **Step 3: Create `app.js`** with frontend analysis logic and visualization

### Task 5: Technical Charts

**Files:**
- Create: `docs/images/tech_landscape.png`
- Create: `docs/images/detection_flow.png`
- Create: `docs/images/tech_trends.png`
- Create: `docs/images/eco_map.png`

- [ ] **Step 1: Create chart generation scripts**
- [ ] **Step 2: Run scripts to generate all 4 PNGs**

### Task 6: README Documentation

**Files:**
- Create: `README.md`

- [ ] **Step 1: Write bilingual (Chinese/English) README**
