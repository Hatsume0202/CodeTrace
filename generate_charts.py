#!/usr/bin/env python3
"""Generate 4 technical charts for CodeTrace documentation."""

import os
import matplotlib
matplotlib.use('Agg')

# ---------------------------------------------------------------------------
# Global font configuration for matplotlib (Chinese text support)
# ---------------------------------------------------------------------------
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# Register and set the Noto Sans CJK SC font globally
FONT_NAME = 'Noto Sans CJK SC'

# Verify the font is findable
available = [f.name for f in fm.fontManager.ttflist if FONT_NAME in f.name]
if not available:
    # Fallback to broader match
    fallback = [f.name for f in fm.fontManager.ttflist if 'Noto Sans CJK' in f.name]
    if fallback:
        FONT_NAME = fallback[0]
        print(f"Using fallback font: {FONT_NAME}")
    else:
        print("WARNING: Noto Sans CJK font not found, using default")
else:
    print(f"Using font: {FONT_NAME}")

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = [FONT_NAME, 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ---------------------------------------------------------------------------
# Global configuration for graphviz
# ---------------------------------------------------------------------------
GRAPHVIZ_FONT = 'Noto Sans CJK SC'
GRAPHVIZ_FONTSIZE = '14'

import numpy as np
from pathlib import Path

OUTPUT_DIR = Path('/work/code-provenance-detector/docs/images')
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =========================================================================
# CHART 1: Technology Landscape Tree  (graphviz)
# =========================================================================
def create_tech_landscape():
    import graphviz

    dot = graphviz.Digraph(
        name='tech_landscape',
        format='png',
        engine='dot',
    )
    dot.attr(
        rankdir='TB',
        bgcolor='#f8f9fa',
        fontname=GRAPHVIZ_FONT,
        fontsize='20',
        label='代码溯源检测技术体系',
        labelloc='t',
        labeljust='c',
        pad='0.5',
        nodesep='0.3',
        ranksep='0.5',
    )

    # Color palette
    root_color = '#1a237e'        # dark indigo
    root_font = '#ffffff'
    branch_colors = ['#283593', '#00695c', '#4a148c', '#b71c1c']
    branch_font = '#ffffff'
    leaf_colors = ['#e8eaf6', '#e0f2f1', '#f3e5f5', '#ffebee']
    leaf_borders = ['#5c6bc0', '#26a69a', '#ab47bc', '#ef5350']

    # Define tree structure: (name, branch_color_idx, custom_attrs?)
    # Root
    dot.node('root', '代码溯源检测技术体系',
             shape='box', style='filled,rounded',
             fillcolor=root_color, fontcolor=root_font,
             fontname=GRAPHVIZ_FONT, fontsize='18')

    # Branches and leaves
    branches = [
        {
            'name': 'AI生成检测',
            'color_idx': 0,
            'leaves': ['统计特征提取', '模式匹配', '熵分析', '命名分析'],
        },
        {
            'name': '开源相似度',
            'color_idx': 1,
            'leaves': ['AST哈希', 'Token N-gram', 'TF-IDF', 'Jaccard距离'],
        },
        {
            'name': 'License合规',
            'color_idx': 2,
            'leaves': ['头部检测', 'SPDX识别', '兼容性矩阵', '风险评估'],
        },
        {
            'name': '综合研判',
            'color_idx': 3,
            'leaves': ['多维评分', '结果聚合', '报告生成'],
        },
    ]

    for b in branches:
        b_node = f'b_{b["color_idx"]}'
        dot.node(b_node, b['name'],
                 shape='box', style='filled,rounded',
                 fillcolor=branch_colors[b['color_idx']],
                 fontcolor=branch_font,
                 fontname=GRAPHVIZ_FONT, fontsize='15')
        dot.edge('root', b_node,
                 fontname=GRAPHVIZ_FONT, fontsize='11')

        for leaf_name in b['leaves']:
            leaf_id = f'l_{b["color_idx"]}_{leaf_name}'
            dot.node(leaf_id, leaf_name,
                     shape='box', style='filled,rounded',
                     fillcolor=leaf_colors[b['color_idx']],
                     color=leaf_borders[b['color_idx']],
                     fontcolor='#212121',
                     fontname=GRAPHVIZ_FONT, fontsize='14')
            dot.edge(b_node, leaf_id,
                     fontname=GRAPHVIZ_FONT, fontsize='11')

    out_path = OUTPUT_DIR / 'tech_landscape'
    dot.render(str(out_path), cleanup=True)
    print(f"Chart 1 saved: {out_path}.png")


# =========================================================================
# CHART 2: Detection Workflow Flowchart  (graphviz)
# =========================================================================
def create_detection_flow():
    import graphviz

    dot = graphviz.Digraph(
        name='detection_flow',
        format='png',
        engine='dot',
    )
    dot.attr(
        rankdir='TB',
        bgcolor='#f8f9fa',
        fontname=GRAPHVIZ_FONT,
        fontsize='14',
        pad='0.5',
        nodesep='0.3',
        ranksep='0.4',
        splines='ortho',
    )

    # Color definitions (light blue to deeper blue gradient)
    color_start = '#bbdefb'
    color_process = '#64b5f6'
    color_deep = '#1e88e5'
    color_diamond = '#fff9c4'
    color_outcome = '#a5d6a7'

    fsz = GRAPHVIZ_FONTSIZE

    # Start node
    dot.node('start', '输入代码',
             shape='oval', style='filled',
             fillcolor=color_start,
             fontname=GRAPHVIZ_FONT, fontsize=fsz)

    # Step 1: Parse AST
    dot.node('parse_ast', '解析AST',
             shape='box', style='filled,rounded',
             fillcolor=color_process, fontcolor='#ffffff',
             fontname=GRAPHVIZ_FONT, fontsize=fsz)

    dot.edge('start', 'parse_ast',
             fontname=GRAPHVIZ_FONT, fontsize='11')

    # Diamond branch node
    dot.node('branch', '',
             shape='diamond', style='filled',
             fillcolor=color_diamond,
             width='0.3', height='0.3',
             fontname=GRAPHVIZ_FONT)
    dot.edge('parse_ast', 'branch',
             fontname=GRAPHVIZ_FONT, fontsize='11')

    # Parallel analysis boxes
    parallel_nodes = [
        ('comment', '注释分析'),
        ('naming', '命名分析'),
        ('structure', '结构分析'),
        ('entropy', '熵分析'),
        ('type_check', '类型分析'),
    ]
    for pid, pname in parallel_nodes:
        dot.node(pid, pname,
                 shape='box', style='filled,rounded',
                 fillcolor=color_process, fontcolor='#ffffff',
                 fontname=GRAPHVIZ_FONT, fontsize='13')
        dot.edge('branch', pid,
                 fontname=GRAPHVIZ_FONT, fontsize='11')

    # Merge -> 特征融合
    dot.node('fusion', '特征融合',
             shape='box', style='filled,rounded',
             fillcolor=color_deep, fontcolor='#ffffff',
             fontname=GRAPHVIZ_FONT, fontsize=fsz)

    # Connect each parallel node to fusion
    for pid, _ in parallel_nodes:
        dot.edge(pid, 'fusion',
                 fontname=GRAPHVIZ_FONT, fontsize='11')

    # Weighted scoring
    dot.node('scoring', '加权评分',
             shape='box', style='filled,rounded',
             fillcolor=color_deep, fontcolor='#ffffff',
             fontname=GRAPHVIZ_FONT, fontsize=fsz)
    dot.edge('fusion', 'scoring',
             fontname=GRAPHVIZ_FONT, fontsize='11')

    # Comprehensive judgment
    dot.node('judgment', '综合研判',
             shape='box', style='filled,rounded',
             fillcolor=color_deep, fontcolor='#ffffff',
             fontname=GRAPHVIZ_FONT, fontsize=fsz)
    dot.edge('scoring', 'judgment',
             fontname=GRAPHVIZ_FONT, fontsize='11')

    # Three outcome arrows
    outcomes = [
        ('ai_prob', 'AI生成概率'),
        ('oss_match', '开源匹配结果'),
        ('license_res', 'License检测结果'),
    ]
    for oid, oname in outcomes:
        dot.node(oid, oname,
                 shape='box', style='filled,rounded',
                 fillcolor=color_outcome,
                 fontname=GRAPHVIZ_FONT, fontsize='13')
        dot.edge('judgment', oid,
                 fontname=GRAPHVIZ_FONT, fontsize='11')

    # Merge to report generation
    # Use a dummy node to join the three outcomes
    with dot.subgraph() as s:
        s.attr(rank='same')
        s.node('report', '生成报告',
               shape='box', style='filled,rounded',
               fillcolor=color_deep, fontcolor='#ffffff',
               fontname=GRAPHVIZ_FONT, fontsize=fsz)

    for oid, _ in outcomes:
        dot.edge(oid, 'report',
                 fontname=GRAPHVIZ_FONT, fontsize='11')

    # Risk level determination
    dot.node('risk', '风险等级判定',
             shape='box', style='filled,rounded',
             fillcolor=color_deep, fontcolor='#ffffff',
             fontname=GRAPHVIZ_FONT, fontsize=fsz)
    dot.edge('report', 'risk',
             fontname=GRAPHVIZ_FONT, fontsize='11')

    # End node
    dot.node('end', '输出结果',
             shape='oval', style='filled',
             fillcolor=color_start,
             fontname=GRAPHVIZ_FONT, fontsize=fsz)
    dot.edge('risk', 'end',
             fontname=GRAPHVIZ_FONT, fontsize='11')

    out_path = OUTPUT_DIR / 'detection_flow'
    dot.render(str(out_path), cleanup=True)
    print(f"Chart 2 saved: {out_path}.png")


# =========================================================================
# CHART 3: Technology Trends Comparison Bar Chart  (matplotlib)
# =========================================================================
def create_tech_trends():
    fig, ax = plt.subplots(figsize=(14, 8))

    approaches = [
        'AST特征分析',
        'N-gram匹配',
        'TF-IDF相似度',
        'Levenshtein距离',
        '熵值分析',
        '模式匹配',
        '类型注解分析',
        '命名风格检测',
        '注释模板匹配',
        '综合加权评分',
    ]

    # Metrics: Accuracy, Speed, Maintainability, Robustness
    metrics = ['准确率', '速度', '可维护性', '鲁棒性']
    colors = ['#6c63ff', '#00d4ff', '#00e676', '#ffab00']

    # Data (each approach has scores for 4 metrics, 0-100)
    data = np.array([
        [88, 72, 65, 78],   # AST特征分析
        [82, 90, 70, 68],   # N-gram匹配
        [75, 85, 80, 60],   # TF-IDF相似度
        [70, 78, 85, 65],   # Levenshtein距离
        [85, 80, 72, 82],   # 熵值分析
        [90, 75, 60, 85],   # 模式匹配
        [78, 82, 88, 70],   # 类型注解分析
        [72, 85, 90, 68],   # 命名风格检测
        [68, 80, 85, 72],   # 注释模板匹配
        [92, 70, 78, 88],   # 综合加权评分
    ])

    x = np.arange(len(approaches))
    n_metrics = len(metrics)
    bar_width = 0.18
    gap = 0.04

    for i, (metric, color) in enumerate(zip(metrics, colors)):
        offset = (i - (n_metrics - 1) / 2) * (bar_width + gap)
        bars = ax.bar(x + offset, data[:, i], bar_width,
                      label=metric, color=color, edgecolor='white',
                      linewidth=0.5, alpha=0.9)

        # Value labels on bars
        for bar, val in zip(bars, data[:, i]):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1.5,
                    f'{val}', ha='center', va='bottom',
                    fontsize=8, fontweight='bold',
                    color='#333333')

    ax.set_xlabel('检测方法', fontsize=14, labelpad=10)
    ax.set_ylabel('评分 (0-100)', fontsize=14, labelpad=10)
    ax.set_title('代码检测技术趋势对比', fontsize=18, fontweight='bold', pad=15)
    ax.set_xticks(x)
    ax.set_xticklabels(approaches, fontsize=11, rotation=25, ha='right')
    ax.set_ylim(0, 105)
    ax.legend(loc='upper right', fontsize=12, framealpha=0.9,
              edgecolor='#cccccc')
    ax.grid(axis='y', linestyle='--', alpha=0.4, color='#999999')
    ax.set_axisbelow(True)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    plt.tight_layout()
    out_path = OUTPUT_DIR / 'tech_trends.png'
    fig.savefig(out_path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"Chart 3 saved: {out_path}")


# =========================================================================
# CHART 4: Open Source Ecosystem Map  (matplotlib)
# =========================================================================
def create_eco_map():
    fig = plt.figure(figsize=(16, 9))
    fig.suptitle('开源生态图谱', fontsize=22, fontweight='bold', y=0.98)

    # ---------------- License usage distribution (left) ----------------
    ax1 = fig.add_subplot(1, 2, 1)

    licenses = ['MIT', 'GPL-3.0', 'Apache-2.0', 'BSD-3',
                'GPL-2.0', 'LGPL', 'MPL', 'AGPL']
    usage = [32, 22, 18, 10, 7, 5, 3, 3]

    # Color by risk: green=permissive, yellow=neutral, red=restrictive
    risk_colors = {
        'MIT':      '#00e676',
        'GPL-3.0':  '#ff5252',
        'Apache-2.0': '#00e676',
        'BSD-3':    '#00e676',
        'GPL-2.0':  '#ff5252',
        'LGPL':     '#ffab00',
        'MPL':      '#ffab00',
        'AGPL':     '#ff5252',
    }
    bar_colors = [risk_colors[lic] for lic in licenses]

    bars = ax1.barh(licenses[::-1], usage[::-1],
                    color=bar_colors[::-1], edgecolor='white',
                    linewidth=1.2, height=0.65)

    for bar, val in zip(bars, usage[::-1]):
        ax1.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                 f'{val}%', va='center', fontsize=11, fontweight='bold',
                 color='#333333')

    ax1.set_xlim(0, 40)
    ax1.set_xlabel('使用占比 (%)', fontsize=13, labelpad=8)
    ax1.set_title('开源License使用分布', fontsize=15, fontweight='bold', pad=12)
    ax1.grid(axis='x', linestyle='--', alpha=0.3, color='#999999')
    ax1.set_axisbelow(True)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)

    # ---------------- License compatibility scatter (right) ----------------
    ax2 = fig.add_subplot(1, 2, 2)

    # Data: Restrictiveness (x), Popularity (y), Usage (size)
    license_data = {
        'MIT':      (1.2, 9.5, 32),
        'Apache-2.0': (1.5, 8.5, 18),
        'BSD-3':    (1.3, 7.0, 10),
        'LGPL':     (3.0, 5.5, 5),
        'MPL':      (2.5, 4.0, 3),
        'GPL-2.0':  (4.0, 6.5, 7),
        'GPL-3.0':  (4.5, 8.0, 22),
        'AGPL':     (5.0, 3.0, 3),
    }

    # Determine point colors by risk
    risk_map = {
        'MIT': '#00e676', 'Apache-2.0': '#00e676', 'BSD-3': '#00e676',
        'LGPL': '#ffab00', 'MPL': '#ffab00',
        'GPL-2.0': '#ff5252', 'GPL-3.0': '#ff5252', 'AGPL': '#ff5252',
    }

    xs = []
    ys = []
    sizes = []
    labels_list = []
    colors_list = []
    for lic, (restr, pop, usg) in license_data.items():
        xs.append(restr)
        ys.append(pop)
        sizes.append(usg * 25)  # scale for visual
        labels_list.append(lic)
        colors_list.append(risk_map[lic])

    ax2.scatter(xs, ys, s=sizes, c=colors_list, alpha=0.75,
                edgecolors='#333333', linewidths=1.0, zorder=5)

    # Label each point
    for lic, (restr, pop, usg) in license_data.items():
        ax2.annotate(lic, (restr, pop),
                     textcoords='offset points', xytext=(8, 5),
                     fontsize=11, fontweight='bold', color='#222222')

    # Quadrant guides (light dashed lines at x=3, y=5)
    ax2.axvline(x=3.0, linestyle='--', alpha=0.25, color='#666666', linewidth=1)
    ax2.axhline(y=5.0, linestyle='--', alpha=0.25, color='#666666', linewidth=1)

    # Quadrant labels
    ax2.text(4.2, 8.0, '高限制/高流行', fontsize=9, alpha=0.4, ha='center')
    ax2.text(4.2, 2.5, '高限制/低流行', fontsize=9, alpha=0.4, ha='center')
    ax2.text(1.5, 8.0, '低限制/高流行', fontsize=9, alpha=0.4, ha='center')
    ax2.text(1.5, 2.5, '低限制/低流行', fontsize=9, alpha=0.4, ha='center')

    ax2.set_xlabel('限制性 (Restrictiveness)', fontsize=13, labelpad=8)
    ax2.set_ylabel('流行度 (Popularity)', fontsize=13, labelpad=8)
    ax2.set_title('License兼容性与流行度', fontsize=15, fontweight='bold', pad=12)
    ax2.set_xlim(0.5, 5.5)
    ax2.set_ylim(1.0, 10.5)
    ax2.grid(True, linestyle='--', alpha=0.2, color='#999999')
    ax2.set_axisbelow(True)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)

    # Legend for risk colors
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor='#00e676', edgecolor='#333333', label='宽松 (Permissive)'),
        Patch(facecolor='#ffab00', edgecolor='#333333', label='中等 (Moderate)'),
        Patch(facecolor='#ff5252', edgecolor='#333333', label='严格 (Restrictive)'),
    ]
    ax2.legend(handles=legend_elements, loc='lower right', fontsize=10,
               framealpha=0.9, edgecolor='#cccccc')

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_path = OUTPUT_DIR / 'eco_map.png'
    fig.savefig(out_path, dpi=200, bbox_inches='tight')
    plt.close(fig)
    print(f"Chart 4 saved: {out_path}")


# =========================================================================
# MAIN
# =========================================================================
if __name__ == '__main__':
    print("Generating Chart 1: Technology Landscape Tree...")
    create_tech_landscape()

    print("Generating Chart 2: Detection Workflow Flowchart...")
    create_detection_flow()

    print("Generating Chart 3: Technology Trends Bar Chart...")
    create_tech_trends()

    print("Generating Chart 4: Open Source Ecosystem Map...")
    create_eco_map()

    print("\nAll 4 charts generated successfully!")
