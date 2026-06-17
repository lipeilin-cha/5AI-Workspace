#!/usr/bin/env python3
# chart_generator.py — 经营分析图表生成器
# 用法: uv run python D:\5AI-Workspace\tools\chart_generator.py <data_json> <output_path>
# 支持: 柱状图、折线图、饼图

import json
import sys
import os

# 设置中文字体，避免乱码
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# 自动查找系统中文字体
_zh_fonts = [f for f in fm.findSystemFonts() if any(k in f.lower() for k in ['simhei', 'msyh', 'simsun', 'yahei', 'microsoft yahei', 'noto sans cjk', 'wenquanyi', 'source han'])]
if _zh_fonts:
    plt.rcParams['font.family'] = fm.FontProperties(fname=_zh_fonts[0]).get_name()
    plt.rcParams['axes.unicode_minus'] = False
else:
    # Fallback: try common names
    for try_font in ['SimHei', 'Microsoft YaHei', 'SimSun', 'Arial Unicode MS']:
        try:
            plt.rcParams['font.family'] = try_font
            break
        except:
            continue

plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 150

def bar_chart(data, title, xlabel, ylabel, out_path):
    """柱状图"""
    fig, ax = plt.subplots(figsize=(10, 6))
    labels = data.get('labels', [])
    values = data.get('values', [])
    colors = data.get('colors', ['#2E86AB'] * len(values))
    
    bars = ax.bar(labels, values, color=colors, edgecolor='white', linewidth=0.5)
    
    # 数值标注
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(values)*0.01,
                f'{val}', ha='center', va='bottom', fontsize=9)
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(axis='y', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches='tight')
    plt.close()
    print(f'[chart] Bar chart saved: {out_path}')
    return out_path

def line_chart(data, title, xlabel, ylabel, out_path):
    """折线图"""
    fig, ax = plt.subplots(figsize=(10, 6))
    
    for series in data.get('series', []):
        label = series.get('name', '')
        x = series.get('x', [])
        y = series.get('y', [])
        color = series.get('color', '#2E86AB')
        ax.plot(x, y, marker='o', label=label, color=color, linewidth=2, markersize=5)
    
    ax.set_title(title, fontsize=14, fontweight='bold', pad=15)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.legend(loc='best', framealpha=0.9)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches='tight')
    plt.close()
    print(f'[chart] Line chart saved: {out_path}')
    return out_path

def pie_chart(data, title, out_path):
    """饼图"""
    fig, ax = plt.subplots(figsize=(8, 8))
    labels = data.get('labels', [])
    values = data.get('values', [])
    
    colors = plt.cm.Set3(range(len(values)))
    wedges, texts, autotexts = ax.pie(
        values, labels=None, autopct='%1.1f%%',
        colors=colors, startangle=90,
        pctdistance=0.85, explode=[0.02]*len(values)
    )
    
    # 图例
    legend_labels = [f'{l} ({v})' for l, v in zip(labels, values)]
    ax.legend(wedges, legend_labels, title=title, loc='center left',
              bbox_to_anchor=(1, 0, 0.5, 1), framealpha=0.9)
    
    for autotext in autotexts:
        autotext.set_fontsize(9)
        autotext.set_fontweight('bold')
    
    plt.tight_layout()
    plt.savefig(out_path, bbox_inches='tight')
    plt.close()
    print(f'[chart] Pie chart saved: {out_path}')
    return out_path

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print('Usage: uv run python chart_generator.py <data.json> <output.png>')
        print('JSON format: {"type":"bar|line|pie", "title":"...", "data":{...}}')
        sys.exit(1)
    
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        spec = json.load(f)
    
    chart_type = spec.get('type', 'bar')
    title = spec.get('title', 'Chart')
    data = spec.get('data', {})
    out_path = sys.argv[2]
    
    if chart_type == 'bar':
        bar_chart(data, title, spec.get('xlabel', ''), spec.get('ylabel', ''), out_path)
    elif chart_type == 'line':
        line_chart(data, title, spec.get('xlabel', ''), spec.get('ylabel', ''), out_path)
    elif chart_type == 'pie':
        pie_chart(data, title, out_path)
    else:
        print(f'Unknown chart type: {chart_type}')
        sys.exit(1)
