#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码坏味道检测器（Code Smell Detector）
一个纯 Python 实现的命令行工具，用于静态检测代码中的常见坏味道。
"""

import argparse
import sys
import os
from typing import List, Optional

# 添加项目路径到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src import (
    __version__, __description__, ScanManager, DEFAULT_IGNORE_PATTERNS
)


def parse_args() -> argparse.Namespace:
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description=__description__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python smell_detector.py src/                     # 扫描 src 目录
  python smell_detector.py main.py                   # 扫描单个文件
  python smell_detector.py . --format html           # 扫描当前目录并生成 HTML 报告
  python smell_detector.py . --ignore "tests/*"     # 扫描时忽略 tests 目录

支持的坏味道类型:
  - Long Method: 过长函数（默认阈值: 50 行）
  - Deep Nesting: 过深嵌套（默认阈值: 4 层）
  - Long Parameter List: 过长参数列表（默认阈值: 5 个）
  - Magic Number: 神奇数字（排除: -1, 0, 1）
  - Duplicate Code: 重复代码块（默认阈值: 10 行，相似度 80%）

支持的文件类型:
  - Python: .py
  - JavaScript: .js
  - TypeScript: .ts
        """
    )

    parser.add_argument(
        'path',
        help='要扫描的文件或目录路径'
    )

    parser.add_argument(
        '--format', '-f',
        choices=['console', 'html'],
        default='console',
        help='报告输出格式 (默认: console)'
    )

    parser.add_argument(
        '--output', '-o',
        help='报告输出路径 (HTML 格式默认: smell_report.html)'
    )

    parser.add_argument(
        '--ignore', '-i',
        action='append',
        default=[],
        help='忽略的文件或目录模式（可多次指定）'
    )

    parser.add_argument(
        '--long-method',
        type=int,
        help='Long Method 阈值（默认: 50 行）'
    )

    parser.add_argument(
        '--deep-nesting',
        type=int,
        help='Deep Nesting 阈值（默认: 4 层）'
    )

    parser.add_argument(
        '--long-parameter',
        type=int,
        help='Long Parameter List 阈值（默认: 5 个）'
    )

    parser.add_argument(
        '--duplicate-lines',
        type=int,
        help='Duplicate Code 最小行数（默认: 10 行）'
    )

    parser.add_argument(
        '--duplicate-similarity',
        type=float,
        help='Duplicate Code 最小相似度（默认: 0.8）'
    )

    parser.add_argument(
        '--version', '-v',
        action='version',
        version=f'代码坏味道检测器 v{__version__}'
    )

    return parser.parse_args()


def build_config(args) -> dict:
    """根据命令行参数构建配置"""
    config = {}

    if args.long_method is not None:
        config['long_method_threshold'] = args.long_method

    if args.deep_nesting is not None:
        config['deep_nesting_threshold'] = args.deep_nesting

    if args.long_parameter is not None:
        config['long_parameter_threshold'] = args.long_parameter

    if args.duplicate_lines is not None:
        config['duplicate_lines_threshold'] = args.duplicate_lines

    if args.duplicate_similarity is not None:
        config['duplicate_similarity_threshold'] = args.duplicate_similarity

    return config


def main():
    """主函数"""
    try:
        args = parse_args()

        # 检查路径是否存在
        if not os.path.exists(args.path):
            print(f"错误: 路径不存在 - {args.path}")
            sys.exit(1)

        # 构建完整的忽略模式列表
        ignore_patterns = DEFAULT_IGNORE_PATTERNS + args.ignore

        # 构建配置
        config = build_config(args)

        # 创建扫描管理器并运行扫描
        manager = ScanManager(config)

        print("=" * 70)
        print("代码坏味道检测器 (Code Smell Detector)")
        print("=" * 70)

        report_output = manager.run(
            target_path=args.path,
            output_format=args.format,
            ignore_patterns=ignore_patterns,
            output_path=args.output
        )

        print("\n" + "=" * 70)
        print("扫描结果:")
        print("=" * 70)
        print(report_output)

        sys.exit(0)

    except KeyboardInterrupt:
        print("\n\n扫描被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n错误: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
