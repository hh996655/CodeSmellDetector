#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码坏味道检测器（Code Smell Detector）
一个纯 Python 实现的命令行工具，用于静态检测代码中的常见坏味道。
"""

__version__ = '1.0.0'
__author__ = 'Code Quality Team'
__description__ = '代码坏味道检测器 - 静态代码质量分析工具'

from .detectors import Smell, DetectionResult, PythonDetector, JSDetector, DetectorFactory
from .reporters import ConsoleReporter, HTMLReporter, ReporterFactory
from .scanner import CodeScanner, ScanManager, DEFAULT_IGNORE_PATTERNS

__all__ = [
    'Smell', 'DetectionResult', 'PythonDetector', 'JSDetector', 'DetectorFactory',
    'ConsoleReporter', 'HTMLReporter', 'ReporterFactory',
    'CodeScanner', 'ScanManager', 'DEFAULT_IGNORE_PATTERNS'
]
