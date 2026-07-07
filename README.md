# CodeTrace 代码溯源检测

[English](#english) | [中文](#chinese)

---

## <a name="chinese"></a>中文

### 简介

CodeTrace 是一个轻量级的开源代码溯源检测工具，用于：
- **AI生成代码检测**：通过统计特征分析判断代码是否由AI生成
- **开源代码相似度匹配**：检测代码是否与已知开源项目相似
- **License合规检查**：识别代码中的开源许可证并评估合规风险

### 特性

- 🚀 **轻量零依赖**：纯Python实现，无需外部ML库
- 📊 **多维特征分析**：注释、命名、熵、结构、类型等6大维度
- 🔍 **内置规则库**：AI模式匹配、开源代码指纹库
- 🎨 **现代化前端**：暗色主题、可视化分析报告
- 📈 **技术图谱**：可视化展示检测原理与生态

### 安装

```bash
git clone <repo-url>
cd code-provenance-detector
pip install -r requirements.txt  # 仅用于图表生成
```

### 使用

```python
from codedetect.analyzer import analyze_code

code = """
def hello(name):
    print(f"Hello, {name}")
"""

result = analyze_code(code)
print(result['overall']['summary'])
```

### 项目结构

```
codedetect/         # Python核心库
├── __init__.py     # 公共API
├── features.py     # 特征提取
├── patterns.py     # AI模式库
├── ai_detector.py  # AI检测器
├── similarity.py   # 相似度匹配
├── license_checker.py  # License检测
└── analyzer.py     # 综合分析
frontend/           # 前端Demo
├── index.html      # 主页面
├── style.css       # 样式
└── app.js          # 前端逻辑
docs/images/        # 技术图表
tests/              # 单元测试
```

### License

MIT

---

## <a name="english"></a>English

### Introduction

CodeTrace is a lightweight open-source code provenance detection tool that provides:
- **AI-generated code detection** through statistical feature analysis
- **Open source similarity matching** against known codebases
- **License compliance checking** with risk assessment

### Features

- 🚀 **Zero external dependencies** for core analysis
- 📊 **Multi-dimensional analysis** across 6 feature categories
- 🔍 **Built-in pattern libraries** for AI and open source matching
- 🎨 **Modern dark-themed frontend** with visualization
- 📈 **Technical diagrams** illustrating detection principles

### Usage

```python
from codedetect.analyzer import analyze_code

result = analyze_code(your_code_string)
print(result['overall']['summary'])
```

### Project Structure

```
codedetect/         # Python core library
├── __init__.py     # Public API
├── features.py     # Feature extraction
├── patterns.py     # AI pattern library
├── ai_detector.py  # AI detector
├── similarity.py   # Similarity matching
├── license_checker.py  # License checker
└── analyzer.py     # Meta analyzer
frontend/           # Frontend demo
├── index.html      # Main page
├── style.css       # Styles
└── app.js          # Frontend logic
docs/images/        # Technical diagrams
tests/              # Unit tests
```

### License

MIT
