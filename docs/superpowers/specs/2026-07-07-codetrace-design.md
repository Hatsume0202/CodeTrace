# CodeTrace — 代码溯源检测工具 设计文档

## 概述

CodeTrace 是一个轻量级开源代码溯源检测工具，用于检测代码是否为 AI 生成、是否与开源代码相似、以及 License 合规性。完全基于纯 Python 统计特征计算，零外部 ML 依赖。

## 架构

```
用户输入代码
    │
    ▼
┌─────────────────────────────────────────────────────┐
│                    analyzer.py                       │
│  (综合分析入口，协调三个子系统)                        │
│                                                      │
│  ┌──────────────┐  ┌──────────┐  ┌───────────────┐  │
│  │ ai_detector  │  │similarity│  │license_checker│  │
│  │   .py        │  │  .py     │  │    .py        │  │
│  │              │  │          │  │               │  │
│  │ features.py  │  │(AST hash │  │(License头检测 │  │
│  │ patterns.py  │  │ n-gram   │  │ SPDX识别     │  │
│  │              │  │指纹匹配) │  │ 兼容性矩阵)   │  │
│  └──────────────┘  └──────────┘  └───────────────┘  │
└─────────────────────────────────────────────────────┘
    │
    ▼
┌─────────────────────────────────────────────────────┐
│                    输出 JSON                         │
│  { overall, ai_analysis, open_source, license }     │
└─────────────────────────────────────────────────────┘
```

## 核心模块

### 1. features.py — 特征提取

提取 6 类特征用于 AI 生成检测：
- 注释特征：比例、风格一致性、docstring 率、模板化程度
- 命名特征：风格一致性、长度分布、语义丰富度、缩写频率
- 熵分析：字符级、token 级、标识符分布熵
- 结构特征：函数长度、嵌套深度、行长分布、空行分布
- 类型与异常：类型注解频率、异常处理模式、import 组织、列表推导式频率

### 2. patterns.py — AI 模式库

定义 AI 生成代码的典型模式：
- 注释模板（Parameters:, Returns:, Raises: 等）
- 命名模式（AI 倾向于完整描述性命名而非缩写）
- 代码结构模式（过度的防御性编程、模板化错误处理）

### 3. ai_detector.py — AI 生成检测

加权评分系统：每个特征输出 0-1 分数，配置权重矩阵加权平均，输出 AI 概率分数和各维度得分。

### 4. similarity.py — 开源相似度检测

- 代码指纹：AST 哈希、Token n-gram (3,4,5)、函数签名哈希
- 相似度算法：Jaccard、Levenshtein、TF-IDF Cosine
- 内置开源代码数据库（示例数据）

### 5. license_checker.py — License 检测

- License 头检测（正则 + SPDX）
- 数据库（MIT, GPL-2/3, Apache-2, BSD-2/3, LGPL, MPL, AGPL）
- 风险评估：Green/Yellow/Red

### 6. analyzer.py — 综合分析

统一入口，协调三个子系统，输出结构化 JSON。

## 前端 Demo

`frontend/` 目录下纯 HTML+CSS+JS，零构建工具：
- 暗色主题（深蓝/紫色渐变背景）
- 代码输入区域
- 结果展示（进度条、徽章、CSS 雷达图）
- 纯前端基础分析功能

## 技术图表

`docs/images/` 目录下 4 张图表：
1. `tech_landscape.png` — 技术全景树状图（graphviz）
2. `detection_flow.png` — 检测流程图（graphviz）
3. `tech_trends.png` — 技术趋势对比柱状图（matplotlib）
4. `eco_map.png` — 开源生态散点+柱状图（matplotlib）

## 测试

`tests/` 目录下包含对核心模块的单元测试。

## 约束

- 零外部 ML 依赖（不使用 scikit-learn 等）
- 所有功能完整实现，无 stub/placeholder
- 中文界面与注释
