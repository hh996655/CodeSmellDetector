#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码扫描模块
"""

import os
import fnmatch
from typing import List, Optional, Set
from .detectors import DetectorFactory, DetectionResult, Smell
from .reporters import ReporterFactory, BaseReporter


class CodeScanner:
    """代码扫描器"""

    def __init__(self, config: Optional[dict] = None):
        """初始化扫描器"""
        self.config = config or {}
        self.supported_extensions = {'.py', '.js', '.ts'}
        self.detector_factory = DetectorFactory()

    def _should_ignore(self, path: str, ignore_patterns: List[str]) -> bool:
        """检查路径是否应该被忽略"""
        if not ignore_patterns:
            return False

        # 获取相对路径
        relative_path = os.path.relpath(path, os.getcwd())

        # 检查是否匹配任何忽略模式
        for pattern in ignore_patterns:
            if fnmatch.fnmatch(relative_path, pattern):
                return True
            if fnmatch.fnmatch(os.path.basename(path), pattern):
                return True

        return False

    def _find_files(self, target_path: str, ignore_patterns: List[str]) -> List[str]:
        """查找目标路径下的所有支持的文件"""
        files_to_scan = []

        if os.path.isfile(target_path):
            # 单个文件
            file_ext = os.path.splitext(target_path)[1]
            if file_ext in self.supported_extensions:
                if not self._should_ignore(target_path, ignore_patterns):
                    files_to_scan.append(target_path)
        elif os.path.isdir(target_path):
            # 目录，递归查找
            for root, _, files in os.walk(target_path):
                if self._should_ignore(root, ignore_patterns):
                    continue

                for file_name in files:
                    file_ext = os.path.splitext(file_name)[1]
                    if file_ext in self.supported_extensions:
                        file_path = os.path.join(root, file_name)
                        if not self._should_ignore(file_path, ignore_patterns):
                            files_to_scan.append(file_path)
        else:
            raise ValueError(f"路径不存在: {target_path}")

        return files_to_scan

    def scan_file(self, file_path: str) -> List[Smell]:
        """扫描单个文件"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        file_ext = os.path.splitext(file_path)[1]

        if file_ext not in self.supported_extensions:
            raise ValueError(f"不支持的文件类型: {file_ext}")

        try:
            # 读取文件内容
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # 创建检测器
            detector = self.detector_factory.create_detector(file_ext, self.config)

            # 检测坏味道
            smells = detector.detect(file_path, content)

            return smells
        except Exception as e:
            raise RuntimeError(f"扫描文件失败 {file_path}: {str(e)}")

    def scan(self, target_path: str, ignore_patterns: Optional[List[str]] = None) -> DetectionResult:
        """扫描目标路径"""
        if ignore_patterns is None:
            ignore_patterns = []

        result = DetectionResult()

        try:
            # 查找所有要扫描的文件
            files_to_scan = self._find_files(target_path, ignore_patterns)

            result.total_files = len(files_to_scan)

            # 扫描每个文件
            for file_path in files_to_scan:
                try:
                    smells = self.scan_file(file_path)
                    result.smells.extend(smells)
                    result.files_scanned += 1
                except Exception as e:
                    print(f"警告: 无法扫描文件 {file_path}: {str(e)}")

            return result
        except Exception as e:
            raise RuntimeError(f"扫描失败: {str(e)}")


class ScanManager:
    """扫描管理器"""

    def __init__(self, config: Optional[dict] = None):
        """初始化管理器"""
        self.config = config or {}
        self.scanner = CodeScanner(config)
        self.reporter_factory = ReporterFactory()

    def run(self, target_path: str, output_format: str = 'console',
            ignore_patterns: Optional[List[str]] = None,
            output_path: Optional[str] = None) -> str:
        """运行扫描"""
        if ignore_patterns is None:
            ignore_patterns = []

        print(f"开始扫描: {target_path}")
        print(f"输出格式: {output_format}")
        if ignore_patterns:
            print(f"忽略模式: {', '.join(ignore_patterns)}")

        # 执行扫描
        result = self.scanner.scan(target_path, ignore_patterns)

        print(f"\n扫描完成:")
        print(f"  总文件数: {result.total_files}")
        print(f"  扫描文件数: {result.files_scanned}")
        print(f"  检测到问题数: {len(result.smells)}")

        # 生成报告
        reporter = self.reporter_factory.create_reporter(output_format)

        if output_format == 'html' and not output_path:
            output_path = 'smell_report.html'

        report_output = reporter.generate(result, output_path)

        return report_output


# 常用的忽略模式
DEFAULT_IGNORE_PATTERNS = [
    '__pycache__',
    '*.pyc',
    '.git',
    'node_modules',
    'dist',
    'build',
    'venv',
    '.venv',
    '.idea',
    '.vscode',
]
