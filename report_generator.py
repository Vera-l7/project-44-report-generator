#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成器 - Report Generator
功能：从CSV/JSON数据生成HTML/Markdown/PDF报告
"""

import csv
import json
import argparse
import sys
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import defaultdict


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
            min-height: 100vh;
            color: #e2e8f0;
            padding: 40px 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        .header {{
            text-align: center;
            margin-bottom: 40px;
            padding: 30px;
            background: rgba(30, 41, 59, 0.8);
            border-radius: 16px;
            border: 1px solid rgba(148, 163, 184, 0.1);
            backdrop-filter: blur(10px);
        }}
        .header h1 {{
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 10px;
        }}
        .header .meta {{
            color: #94a3b8;
            font-size: 0.9rem;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}
        .stat-card {{
            background: rgba(30, 41, 59, 0.8);
            border-radius: 12px;
            padding: 24px;
            border: 1px solid rgba(148, 163, 184, 0.1);
            backdrop-filter: blur(10px);
            transition: transform 0.3s ease;
        }}
        .stat-card:hover {{
            transform: translateY(-4px);
        }}
        .stat-card .label {{
            color: #94a3b8;
            font-size: 0.85rem;
            margin-bottom: 8px;
        }}
        .stat-card .value {{
            font-size: 2rem;
            font-weight: 700;
            color: #60a5fa;
        }}
        .section {{
            background: rgba(30, 41, 59, 0.8);
            border-radius: 16px;
            padding: 30px;
            margin-bottom: 30px;
            border: 1px solid rgba(148, 163, 184, 0.1);
            backdrop-filter: blur(10px);
        }}
        .section h2 {{
            font-size: 1.5rem;
            margin-bottom: 20px;
            color: #e2e8f0;
            display: flex;
            align-items: center;
            gap: 10px;
        }}
        .section h2::before {{
            content: '';
            width: 4px;
            height: 24px;
            background: linear-gradient(135deg, #60a5fa 0%, #a78bfa 100%);
            border-radius: 2px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid rgba(148, 163, 184, 0.1);
        }}
        th {{
            background: rgba(15, 23, 42, 0.6);
            font-weight: 600;
            color: #60a5fa;
            text-transform: uppercase;
            font-size: 0.75rem;
            letter-spacing: 0.5px;
        }}
        tr:hover td {{
            background: rgba(15, 23, 42, 0.3);
        }}
        td {{
            color: #cbd5e1;
        }}
        .chart-container {{
            margin-top: 20px;
        }}
        .bar-chart {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}
        .bar-item {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .bar-label {{
            min-width: 120px;
            color: #94a3b8;
            font-size: 0.9rem;
        }}
        .bar-wrapper {{
            flex: 1;
            height: 28px;
            background: rgba(15, 23, 42, 0.6);
            border-radius: 14px;
            overflow: hidden;
        }}
        .bar-fill {{
            height: 100%;
            background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 100%);
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: flex-end;
            padding-right: 12px;
            font-size: 0.8rem;
            font-weight: 600;
            color: white;
            transition: width 0.5s ease;
        }}
        .bar-value {{
            min-width: 60px;
            text-align: right;
            color: #e2e8f0;
            font-weight: 600;
        }}
        .footer {{
            text-align: center;
            padding: 30px;
            color: #64748b;
            font-size: 0.85rem;
        }}
        @media (max-width: 768px) {{
            .header h1 {{
                font-size: 1.8rem;
            }}
            .stats-grid {{
                grid-template-columns: 1fr;
            }}
            table {{
                font-size: 0.85rem;
            }}
            th, td {{
                padding: 8px 12px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        {content}
    </div>
</body>
</html>
"""


def read_data_file(filepath: str) -> List[Dict[str, Any]]:
    """读取数据文件（CSV或JSON）"""
    ext = Path(filepath).suffix.lower()

    try:
        if ext == '.csv':
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                return list(reader)
        elif ext == '.json':
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return data
                elif isinstance(data, dict):
                    return [data]
                else:
                    return []
        else:
            print(f"错误：不支持的文件格式 '{ext}'，请使用CSV或JSON文件")
            sys.exit(1)
    except FileNotFoundError:
        print(f"错误：文件 '{filepath}' 不存在")
        sys.exit(1)
    except Exception as e:
        print(f"错误：读取文件失败 - {e}")
        sys.exit(1)


def analyze_data(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """分析数据并生成统计信息"""
    if not data:
        return {}

    stats = {
        'total_rows': len(data),
        'total_cols': len(data[0]),
        'columns': list(data[0].keys()),
        'column_stats': {}
    }

    for col in data[0].keys():
        values = [str(row.get(col, '')).strip() for row in data if row.get(col)]
        non_empty = [v for v in values if v]

        col_stat = {
            'total': len(values),
            'non_empty': len(non_empty),
            'empty': len(values) - len(non_empty),
            'unique': len(set(non_empty)),
        }

        # 尝试数值统计
        numeric_values = []
        for v in non_empty:
            try:
                numeric_values.append(float(v))
            except:
                pass

        if numeric_values:
            col_stat['is_numeric'] = True
            col_stat['min'] = min(numeric_values)
            col_stat['max'] = max(numeric_values)
            col_stat['avg'] = sum(numeric_values) / len(numeric_values)
            col_stat['sum'] = sum(numeric_values)
        else:
            col_stat['is_numeric'] = False
            # 统计频率
            freq = defaultdict(int)
            for v in non_empty:
                freq[v] += 1
            col_stat['top_values'] = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:5]

        stats['column_stats'][col] = col_stat

    return stats


def generate_html_report(data: List[Dict[str, Any]], stats: Dict[str, Any], title: str) -> str:
    """生成HTML报告"""
    # 生成头部
    header_html = f'''
        <div class="header">
            <h1>{title}</h1>
            <div class="meta">生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
        </div>
    '''

    # 生成统计卡片
    stats_html = '<div class="stats-grid">'
    stats_html += f'''
        <div class="stat-card">
            <div class="label">总记录数</div>
            <div class="value">{stats['total_rows']:,}</div>
        </div>
        <div class="stat-card">
            <div class="label">总列数</div>
            <div class="value">{stats['total_cols']}</div>
        </div>
    '''

    # 数值列统计
    numeric_cols = [col for col, s in stats['column_stats'].items() if s.get('is_numeric')]
    if numeric_cols:
        col = numeric_cols[0]
        s = stats['column_stats'][col]
        stats_html += f'''
            <div class="stat-card">
                <div class="label">{col} (平均值)</div>
                <div class="value">{s['avg']:.2f}</div>
            </div>
        '''

    stats_html += '</div>'

    # 生成数据预览表格
    preview_rows = min(10, len(data))
    table_html = '<div class="section"><h2>数据预览</h2><table><thead><tr>'
    for col in stats['columns']:
        table_html += f'<th>{col}</th>'
    table_html += '</tr></thead><tbody>'

    for row in data[:preview_rows]:
        table_html += '<tr>'
        for col in stats['columns']:
            val = str(row.get(col, ''))[:50]
            table_html += f'<td>{val}</td>'
        table_html += '</tr>'

    table_html += '</tbody></table></div>'

    # 生成列统计
    column_stats_html = '<div class="section"><h2>列统计信息</h2>'
    for col, s in stats['column_stats'].items():
        column_stats_html += f'''
            <div style="margin-bottom: 20px; padding: 16px; background: rgba(15, 23, 42, 0.4); border-radius: 8px;">
                <h3 style="color: #60a5fa; margin-bottom: 10px;">{col}</h3>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; color: #94a3b8; font-size: 0.9rem;">
                    <div>非空值: <strong style="color: #e2e8f0;">{s['non_empty']}</strong></div>
                    <div>唯一值: <strong style="color: #e2e8f0;">{s['unique']}</strong></div>
        '''
        if s.get('is_numeric'):
            column_stats_html += f'''
                    <div>最小值: <strong style="color: #e2e8f0;">{s['min']:.2f}</strong></div>
                    <div>最大值: <strong style="color: #e2e8f0;">{s['max']:.2f}</strong></div>
                    <div>平均值: <strong style="color: #e2e8f0;">{s['avg']:.2f}</strong></div>
            '''
        column_stats_html += '</div></div>'
    column_stats_html += '</div>'

    # 生成频率图表（对于非数值列）
    charts_html = ''
    for col, s in stats['column_stats'].items():
        if not s.get('is_numeric') and s.get('top_values'):
            charts_html += f'<div class="section"><h2>{col} - 分布统计</h2><div class="bar-chart">'
            max_count = max(v[1] for v in s['top_values'])
            for val, count in s['top_values']:
                percentage = (count / max_count) * 100
                charts_html += f'''
                    <div class="bar-item">
                        <div class="bar-label">{val[:20]}</div>
                        <div class="bar-wrapper">
                            <div class="bar-fill" style="width: {percentage}%">{count}</div>
                        </div>
                        <div class="bar-value">{count}</div>
                    </div>
                '''
            charts_html += '</div></div>'

    # 页脚
    footer_html = f'''
        <div class="footer">
            <p>由 Report Generator 生成 | 共 {stats['total_rows']} 条记录</p>
        </div>
    '''

    content = header_html + stats_html + table_html + column_stats_html + charts_html + footer_html
    return HTML_TEMPLATE.format(title=title, content=content)


def generate_markdown_report(data: List[Dict[str, Any]], stats: Dict[str, Any], title: str) -> str:
    """生成Markdown报告"""
    md = f"# {title}\n\n"
    md += f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"

    # 概览
    md += "## 📊 数据概览\n\n"
    md += f"- **总记录数**: {stats['total_rows']:,}\n"
    md += f"- **总列数**: {stats['total_cols']}\n\n"

    # 列统计
    md += "## 📋 列统计\n\n"
    for col, s in stats['column_stats'].items():
        md += f"### {col}\n\n"
        md += f"- 非空值: {s['non_empty']}\n"
        md += f"- 唯一值: {s['unique']}\n"
        if s.get('is_numeric'):
            md += f"- 最小值: {s['min']:.2f}\n"
            md += f"- 最大值: {s['max']:.2f}\n"
            md += f"- 平均值: {s['avg']:.2f}\n"
            md += f"- 总和: {s['sum']:.2f}\n"
        else:
            md += "- 高频值:\n"
            for val, count in s.get('top_values', [])[:3]:
                md += f"  - {val}: {count}\n"
        md += "\n"

    # 数据预览
    md += "## 📄 数据预览\n\n"
    md += "| " + " | ".join(stats['columns']) + " |\n"
    md += "| " + " | ".join(["---"] * len(stats['columns'])) + " |\n"

    for row in data[:20]:
        md += "| " + " | ".join(str(row.get(col, ''))[:30] for col in stats['columns']) + " |\n"

    if len(data) > 20:
        md += f"\n*... 还有 {len(data) - 20} 条记录 ...*\n"

    return md


def cmd_html(args):
    """生成HTML报告"""
    print(f"正在读取数据文件: {args.input}")
    data = read_data_file(args.input)
    print(f"✓ 已读取 {len(data)} 条记录")

    print("正在分析数据...")
    stats = analyze_data(data)

    title = args.title or f"数据报告 - {Path(args.input).stem}"

    print(f"正在生成HTML报告...")
    html_content = generate_html_report(data, stats, title)

    output_file = args.output or f"{Path(args.input).stem}_report.html"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)

    print(f"✓ HTML报告已生成: {output_file}")


def cmd_markdown(args):
    """生成Markdown报告"""
    print(f"正在读取数据文件: {args.input}")
    data = read_data_file(args.input)
    print(f"✓ 已读取 {len(data)} 条记录")

    print("正在分析数据...")
    stats = analyze_data(data)

    title = args.title or f"数据报告 - {Path(args.input).stem}"

    print(f"正在生成Markdown报告...")
    md_content = generate_markdown_report(data, stats, title)

    output_file = args.output or f"{Path(args.input).stem}_report.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(md_content)

    print(f"✓ Markdown报告已生成: {output_file}")


def cmd_summary(args):
    """快速数据摘要"""
    print(f"正在读取数据文件: {args.input}")
    data = read_data_file(args.input)
    print(f"✓ 已读取 {len(data)} 条记录\n")

    stats = analyze_data(data)

    print("=" * 60)
    print(f"  数据摘要 - {Path(args.input).name}")
    print("=" * 60)
    print(f"\n总记录数: {stats['total_rows']:,}")
    print(f"总列数: {stats['total_cols']}")
    print(f"\n列信息:")

    for col, s in stats['column_stats'].items():
        print(f"\n  [{col}]")
        print(f"    非空值: {s['non_empty']} / {s['total']}")
        print(f"    唯一值: {s['unique']}")

        if s.get('is_numeric'):
            print(f"    数值范围: {s['min']:.2f} ~ {s['max']:.2f}")
            print(f"    平均值: {s['avg']:.2f}")
        else:
            print(f"    高频值:")
            for val, count in s.get('top_values', [])[:3]:
                print(f"      - {val}: {count}")


def main():
    parser = argparse.ArgumentParser(
        description='报告生成器 - 从CSV/JSON数据生成HTML/Markdown报告',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s html data.csv                    # 生成HTML报告
  %(prog)s markdown data.json -t "销售报告"  # 生成Markdown报告
  %(prog)s summary data.csv                 # 显示数据摘要
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='可用命令')

    # html 命令
    html_parser = subparsers.add_parser('html', help='生成HTML报告')
    html_parser.add_argument('input', help='输入数据文件 (CSV或JSON)')
    html_parser.add_argument('-o', '--output', help='输出HTML文件路径')
    html_parser.add_argument('-t', '--title', help='报告标题')

    # markdown 命令
    md_parser = subparsers.add_parser('markdown', help='生成Markdown报告')
    md_parser.add_argument('input', help='输入数据文件 (CSV或JSON)')
    md_parser.add_argument('-o', '--output', help='输出Markdown文件路径')
    md_parser.add_argument('-t', '--title', help='报告标题')

    # summary 命令
    summary_parser = subparsers.add_parser('summary', help='显示数据摘要')
    summary_parser.add_argument('input', help='输入数据文件 (CSV或JSON)')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    commands = {
        'html': cmd_html,
        'markdown': cmd_markdown,
        'summary': cmd_summary,
    }

    commands[args.command](args)


if __name__ == '__main__':
    main()
