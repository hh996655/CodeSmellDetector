#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报告生成模块
"""

import os
import json
from typing import List, Dict
from dataclasses import asdict
from .detectors import Smell, DetectionResult


class BaseReporter:
    """报告生成器基类"""

    def generate(self, result: DetectionResult, output_path: str = None) -> str:
        """生成报告"""
        raise NotImplementedError()


class ConsoleReporter(BaseReporter):
    """控制台报告生成器（支持彩色输出）"""

    # ANSI 颜色代码
    COLORS = {
        'low': '\033[92m',    # 绿色
        'medium': '\033[93m', # 黄色
        'high': '\033[91m',   # 红色
        'reset': '\033[0m',   # 重置颜色
        'bold': '\033[1m',    # 粗体
    }

    def __init__(self, use_color: bool = True):
        """初始化"""
        self.use_color = use_color

    def _colorize(self, text: str, color: str) -> str:
        """着色文本"""
        if not self.use_color:
            return text
        return f"{self.COLORS.get(color, '')}{text}{self.COLORS['reset']}"

    def generate(self, result: DetectionResult, output_path: str = None) -> str:
        """生成控制台报告"""
        report_parts = []

        # 项目概述
        report_parts.append(self._colorize("代码坏味道检测报告", 'bold'))
        report_parts.append(f"扫描文件数: {result.total_files}")
        report_parts.append(f"检测到问题数: {len(result.smells)}")
        report_parts.append("")

        # 按文件分组显示问题
        file_smells = {}
        for smell in result.smells:
            if smell.file_path not in file_smells:
                file_smells[smell.file_path] = []
            file_smells[smell.file_path].append(smell)

        for file_path, smells in file_smells.items():
            report_parts.append(self._colorize(f"文件: {file_path}", 'bold'))

            for smell in smells:
                severity_color = smell.severity
                line_info = f"  第 {smell.line_number} 行 - "
                smell_info = self._colorize(f"{smell.smell_type} ({smell.severity})", severity_color)
                message = f" - {smell.message}"
                suggestion = f"    建议: {smell.suggestion}"

                report_parts.append(line_info + smell_info + message)
                report_parts.append(suggestion)

            report_parts.append("")

        # 统计信息
        severity_counts = {
            'low': 0,
            'medium': 0,
            'high': 0,
        }
        type_counts = {}

        for smell in result.smells:
            severity_counts[smell.severity] += 1
            type_counts[smell.smell_type] = type_counts.get(smell.smell_type, 0) + 1

        report_parts.append(self._colorize("统计信息", 'bold'))
        report_parts.append(f"严重程度分布:")
        for severity, count in severity_counts.items():
            if count > 0:
                report_parts.append(f"  {self._colorize(severity, severity)}: {count}")

        report_parts.append(f"\n坏味道类型分布:")
        for smell_type, count in type_counts.items():
            report_parts.append(f"  {smell_type}: {count}")

        report_parts.append(f"\n总计: {len(result.smells)} 个问题 "
                           f"({severity_counts['low']} low, "
                           f"{severity_counts['medium']} medium, "
                           f"{severity_counts['high']} high)")

        # 返回完整报告
        full_report = '\n'.join(report_parts)

        # 如果指定了输出路径，将报告写入文件
        if output_path:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(full_report)

        return full_report


class HTMLReporter(BaseReporter):
    """HTML报告生成器"""

    # HTML 模板
    HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>代码坏味道检测报告</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background-color: #f5f5f5;
            color: #333;
            line-height: 1.6;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background-color: #4a90d9;
            color: white;
            padding: 30px 0;
            margin-bottom: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        header h1 {
            font-size: 2.5em;
            text-align: center;
            margin-bottom: 10px;
        }

        header .subtitle {
            text-align: center;
            font-size: 1.1em;
            opacity: 0.9;
        }

        .summary {
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }

        .summary h2 {
            color: #4a90d9;
            margin-bottom: 20px;
            font-size: 1.8em;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .stat-card {
            background-color: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            border-left: 4px solid #4a90d9;
            transition: transform 0.2s;
        }

        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }

        .stat-card .number {
            font-size: 2.5em;
            font-weight: bold;
            color: #4a90d9;
            margin-bottom: 5px;
        }

        .stat-card .label {
            font-size: 0.9em;
            color: #666;
        }

        .charts {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 30px;
            margin-bottom: 30px;
        }

        .chart-container {
            background-color: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }

        .chart-container h3 {
            color: #4a90d9;
            margin-bottom: 20px;
            font-size: 1.3em;
        }

        .smells-section {
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            margin-bottom: 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }

        .smells-section h2 {
            color: #4a90d9;
            margin-bottom: 20px;
            font-size: 1.8em;
        }

        .file-group {
            margin-bottom: 30px;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            overflow: hidden;
        }

        .file-header {
            background-color: #f8f9fa;
            padding: 15px 20px;
            cursor: pointer;
            user-select: none;
            transition: background-color 0.2s;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .file-header:hover {
            background-color: #e9ecef;
        }

        .file-header h3 {
            color: #333;
            font-size: 1.2em;
        }

        .file-issues-count {
            background-color: #4a90d9;
            color: white;
            padding: 5px 12px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: bold;
        }

        .file-content {
            padding: 0 20px;
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease, padding 0.3s ease;
        }

        .file-content.expanded {
            padding: 20px;
            max-height: 2000px;
        }

        .smell-item {
            background-color: #fafafa;
            padding: 20px;
            margin-bottom: 15px;
            border-radius: 8px;
            border-left: 4px solid #ccc;
            transition: border-color 0.2s, box-shadow 0.2s;
        }

        .smell-item:hover {
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }

        .smell-item.low {
            border-left-color: #5cb85c;
        }

        .smell-item.medium {
            border-left-color: #f0ad4e;
        }

        .smell-item.high {
            border-left-color: #d9534f;
        }

        .smell-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }

        .smell-info {
            flex: 1;
        }

        .smell-line {
            font-weight: bold;
            color: #4a90d9;
            margin-bottom: 5px;
            font-size: 1.1em;
        }

        .smell-type {
            display: inline-block;
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 0.85em;
            font-weight: bold;
            margin-right: 10px;
        }

        .smell-type.low {
            background-color: #d4edda;
            color: #155724;
        }

        .smell-type.medium {
            background-color: #fff3cd;
            color: #856404;
        }

        .smell-type.high {
            background-color: #f8d7da;
            color: #721c24;
        }

        .smell-message {
            color: #555;
            margin-bottom: 10px;
            line-height: 1.5;
        }

        .smell-suggestion {
            background-color: #e7f3ff;
            padding: 12px;
            border-radius: 4px;
            color: #0066cc;
            font-size: 0.95em;
            border-left: 3px solid #4a90d9;
        }

        .smell-suggestion::before {
            content: "💡 建议: ";
            font-weight: bold;
        }

        footer {
            text-align: center;
            padding: 30px 0;
            color: #666;
            font-size: 0.9em;
        }

        /* 响应式设计 */
        @media (max-width: 768px) {
            header h1 {
                font-size: 1.8em;
            }

            .summary {
                padding: 20px;
            }

            .charts {
                grid-template-columns: 1fr;
            }

            .smells-section {
                padding: 20px;
            }

            .smell-header {
                flex-direction: column;
                align-items: flex-start;
            }

            .smell-type {
                margin-bottom: 10px;
            }
        }

        /* 图表样式 */
        .pie-chart {
            width: 100%;
            height: 300px;
            display: flex;
            justify-content: center;
            align-items: center;
        }

        .bar-chart {
            width: 100%;
            height: 300px;
            display: flex;
            justify-content: center;
            align-items: flex-end;
        }

        .bar {
            width: 80px;
            margin: 0 10px;
            background-color: #4a90d9;
            border-radius: 4px 4px 0 0;
            transition: height 0.5s ease;
            position: relative;
        }

        .bar.low {
            background-color: #5cb85c;
        }

        .bar.medium {
            background-color: #f0ad4e;
        }

        .bar.high {
            background-color: #d9534f;
        }

        .bar-label {
            position: absolute;
            bottom: -25px;
            left: 0;
            right: 0;
            text-align: center;
            font-size: 0.85em;
            color: #666;
        }

        .bar-value {
            position: absolute;
            top: -25px;
            left: 0;
            right: 0;
            text-align: center;
            font-weight: bold;
            color: #333;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>代码坏味道检测报告</h1>
            <p class="subtitle">静态代码质量分析结果</p>
        </header>

        <div class="summary">
            <h2>项目概述</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="number">{total_files}</div>
                    <div class="label">扫描文件数</div>
                </div>
                <div class="stat-card">
                    <div class="number">{total_smells}</div>
                    <div class="label">总问题数</div>
                </div>
                <div class="stat-card">
                    <div class="number">{high_count}</div>
                    <div class="label">高严重度问题</div>
                </div>
                <div class="stat-card">
                    <div class="number">{medium_count}</div>
                    <div class="label">中严重度问题</div>
                </div>
                <div class="stat-card">
                    <div class="number">{low_count}</div>
                    <div class="label">低严重度问题</div>
                </div>
            </div>
        </div>

        <div class="charts">
            <div class="chart-container">
                <h3>坏味道类型分布</h3>
                <div class="pie-chart">
                    <svg width="300" height="300" viewBox="0 0 300 300">
                        <circle cx="150" cy="150" r="100" fill="#f0f0f0" />
                        <!-- 饼图数据将由JavaScript动态生成 -->
                    </svg>
                    <div id="type-legend" style="margin-left: 20px;">
                        <!-- 图例将由JavaScript动态生成 -->
                    </div>
                </div>
            </div>

            <div class="chart-container">
                <h3>严重程度分布</h3>
                <div class="bar-chart" id="severity-chart">
                    <!-- 柱状图将由JavaScript动态生成 -->
                </div>
            </div>
        </div>

        <div class="smells-section">
            <h2>详细问题列表</h2>
            {file_groups}
        </div>

        <footer>
            <p>代码坏味道检测器 (Code Smell Detector) - Python 命令行工具</p>
            <p>生成时间: {timestamp}</p>
        </footer>
    </div>

    <script>
        // 展开/折叠文件问题
        document.querySelectorAll('.file-header').forEach(header => {
            header.addEventListener('click', () => {
                const content = header.nextElementSibling;
                content.classList.toggle('expanded');

                // 更新图标
                const icon = header.querySelector('.expand-icon');
                if (icon) {
                    icon.textContent = content.classList.contains('expanded') ? '▼' : '▶';
                }
            });
        });

        // 生成饼图和图例
        function generatePieChart(typeData) {
            const svg = document.querySelector('.pie-chart svg');
            const legend = document.getElementById('type-legend');
            const centerX = 150, centerY = 150, radius = 100;

            let startAngle = -Math.PI / 2; // 从顶部开始
            const total = Object.values(typeData).reduce((sum, count) => sum + count, 0);

            // 颜色列表
            const colors = [
                '#4a90d9', '#5cb85c', '#f0ad4e', '#d9534f',
                '#96ceb4', '#ffeead', '#ff6f69', '#92a8d1'
            ];

            let colorIndex = 0;

            // 清空现有内容
            while (svg.lastChild.tagName !== 'CIRCLE') {
                svg.removeChild(svg.lastChild);
            }
            legend.innerHTML = '';

            // 生成饼图切片和图例
            Object.entries(typeData).forEach(([type, count]) => {
                if (count === 0) return;

                const sliceAngle = (count / total) * 2 * Math.PI;
                const endAngle = startAngle + sliceAngle;

                // 计算切片路径
                const x1 = centerX + radius * Math.cos(startAngle);
                const y1 = centerY + radius * Math.sin(startAngle);
                const x2 = centerX + radius * Math.cos(endAngle);
                const y2 = centerY + radius * Math.sin(endAngle);

                // 大弧标志
                const largeArcFlag = sliceAngle > Math.PI ? 1 : 0;

                // 创建路径
                const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
                const d = `M ${centerX},${centerY} L ${x1},${y1} A ${radius},${radius} 0 ${largeArcFlag},1 ${x2},${y2} Z`;

                path.setAttribute('d', d);
                path.setAttribute('fill', colors[colorIndex % colors.length]);
                path.setAttribute('stroke', '#fff');
                path.setAttribute('stroke-width', '2');

                svg.appendChild(path);

                // 创建图例项
                const legendItem = document.createElement('div');
                legendItem.style.marginBottom = '8px';
                legendItem.style.display = 'flex';
                legendItem.style.alignItems = 'center';

                const colorBox = document.createElement('div');
                colorBox.style.width = '16px';
                colorBox.style.height = '16px';
                colorBox.style.backgroundColor = colors[colorIndex % colors.length];
                colorBox.style.borderRadius = '4px';
                colorBox.style.marginRight = '8px';

                const label = document.createElement('span');
                label.textContent = `${type}: ${count}`;
                label.style.fontSize = '0.9em';

                legendItem.appendChild(colorBox);
                legendItem.appendChild(label);
                legend.appendChild(legendItem);

                startAngle = endAngle;
                colorIndex++;
            });

            // 添加中心文字
            const text = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            text.setAttribute('x', centerX);
            text.setAttribute('y', centerY);
            text.setAttribute('text-anchor', 'middle');
            text.setAttribute('dominant-baseline', 'middle');
            text.setAttribute('font-size', '18');
            text.setAttribute('font-weight', 'bold');
            text.setAttribute('fill', '#333');
            text.textContent = total;

            const text2 = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            text2.setAttribute('x', centerX);
            text2.setAttribute('y', centerY + 20);
            text2.setAttribute('text-anchor', 'middle');
            text2.setAttribute('dominant-baseline', 'middle');
            text2.setAttribute('font-size', '12');
            text2.setAttribute('fill', '#666');
            text2.textContent = '个问题';

            svg.appendChild(text);
            svg.appendChild(text2);
        }

        // 生成柱状图
        function generateBarChart(severityData) {
            const chart = document.getElementById('severity-chart');
            chart.innerHTML = '';

            const maxCount = Math.max(...Object.values(severityData));
            const barHeightBase = 200;

            const severityInfo = {
                'low': { label: '低', className: 'low' },
                'medium': { label: '中', className: 'medium' },
                'high': { label: '高', className: 'high' }
            };

            Object.entries(severityInfo).forEach(([key, info]) => {
                const count = severityData[key] || 0;
                const barHeight = maxCount > 0 ? (count / maxCount) * barHeightBase : 0;

                const bar = document.createElement('div');
                bar.className = `bar ${info.className}`;
                bar.style.height = `${barHeight}px`;
                bar.style.opacity = barHeight > 0 ? '1' : '0.3';

                // 显示数值
                const value = document.createElement('div');
                value.className = 'bar-value';
                value.textContent = count;

                // 显示标签
                const label = document.createElement('div');
                label.className = 'bar-label';
                label.textContent = info.label;

                bar.appendChild(value);
                bar.appendChild(label);
                chart.appendChild(bar);
            });
        }

        // 初始化图表
        const typeData = {
            'Long Method': {type_count}.Long Method || 0,
            'Deep Nesting': {type_count}.Deep Nesting || 0,
            'Long Parameter List': {type_count}.Long Parameter List || 0,
            'Magic Number': {type_count}.Magic Number || 0,
            'Duplicate Code': {type_count}.Duplicate Code || 0
        };

        const severityData = {
            'low': {severity_counts}.low || 0,
            'medium': {severity_counts}.medium || 0,
            'high': {severity_counts}.high || 0
        };

        generatePieChart(typeData);
        generateBarChart(severityData);

        // 平滑动画
        setTimeout(() => {
            document.querySelectorAll('.bar').forEach(bar => {
                const height = bar.style.height;
                bar.style.height = '0';
                setTimeout(() => {
                    bar.style.height = height;
                }, 100);
            });
        }, 100);
    </script>
</body>
</html>
"""

    def generate(self, result: DetectionResult, output_path: str = "smell_report.html") -> str:
        """生成HTML报告"""
        import datetime

        # 计算统计信息
        severity_counts = {
            'low': 0,
            'medium': 0,
            'high': 0,
        }
        type_counts = {
            'Long Method': 0,
            'Deep Nesting': 0,
            'Long Parameter List': 0,
            'Magic Number': 0,
            'Duplicate Code': 0,
        }

        for smell in result.smells:
            severity_counts[smell.severity] += 1
            if smell.smell_type in type_counts:
                type_counts[smell.smell_type] += 1
            else:
                type_counts[smell.smell_type] = 1

        # 按文件分组
        file_smells = {}
        for smell in result.smells:
            if smell.file_path not in file_smells:
                file_smells[smell.file_path] = []
            file_smells[smell.file_path].append(smell)

        # 生成文件分组HTML
        file_groups_html = []
        for file_path, smells in file_smells.items():
            smell_items_html = []
            for smell in smells:
                smell_item_html = f"""
<div class="smell-item {smell.severity}">
    <div class="smell-header">
        <div class="smell-info">
            <div class="smell-line">第 {smell.line_number} 行</div>
            <span class="smell-type {smell.severity}">{smell.smell_type} ({smell.severity})</span>
        </div>
    </div>
    <div class="smell-message">{smell.message}</div>
    <div class="smell-suggestion">{smell.suggestion}</div>
</div>
"""
                smell_items_html.append(smell_item_html)

            file_group_html = f"""
<div class="file-group">
    <div class="file-header">
        <h3>{file_path}</h3>
        <span class="file-issues-count">{len(smells)}</span>
    </div>
    <div class="file-content">
        {''.join(smell_items_html)}
    </div>
</div>
"""
            file_groups_html.append(file_group_html)

        # 替换模板变量
        html_content = self.HTML_TEMPLATE.format(
            total_files=result.total_files,
            total_smells=len(result.smells),
            high_count=severity_counts['high'],
            medium_count=severity_counts['medium'],
            low_count=severity_counts['low'],
            severity_counts=json.dumps(severity_counts),
            type_count=json.dumps(type_counts),
            file_groups=''.join(file_groups_html),
            timestamp=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        )

        # 写入文件
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return f"HTML 报告已生成: {output_path}"


class ReporterFactory:
    """报告生成器工厂类"""

    @staticmethod
    def create_reporter(format_type: str, **kwargs) -> BaseReporter:
        """创建报告生成器"""
        if format_type == 'console':
            return ConsoleReporter(**kwargs)
        elif format_type == 'html':
            return HTMLReporter(**kwargs)
        else:
            raise ValueError(f"不支持的报告格式: {format_type}")
