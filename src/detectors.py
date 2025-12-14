#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
代码坏味道检测器核心模块
"""

import ast
import re
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field


@dataclass
class Smell:
    """表示代码坏味道的数据类"""
    file_path: str
    line_number: int
    smell_type: str
    severity: str  # low / medium / high
    message: str
    suggestion: str


@dataclass
class DetectionResult:
    """检测结果容器"""
    smells: List[Smell] = field(default_factory=list)
    total_files: int = 0
    files_scanned: int = 0


class BaseDetector:
    """检测器基类"""
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.default_config = {
            'long_method_threshold': 50,
            'deep_nesting_threshold': 4,
            'long_parameter_threshold': 5,
            'magic_number_exclusions': {-1, 0, 1},
            'duplicate_lines_threshold': 10,
            'duplicate_similarity_threshold': 0.8
        }

    def get_config(self, key: str):
        """获取配置值，使用默认值作为回退"""
        return self.config.get(key, self.default_config.get(key))


class PythonDetector(BaseDetector):
    """Python代码检测器"""

    def detect(self, file_path: str, content: str) -> List[Smell]:
        """检测Python文件中的代码坏味道"""
        smells = []

        # 解析AST
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            smells.append(Smell(
                file_path=file_path,
                line_number=e.lineno,
                smell_type="Syntax Error",
                severity="high",
                message=f"语法错误: {e.msg}",
                suggestion="修复语法错误后重新扫描"
            ))
            return smells

        # 检测各种坏味道
        smells.extend(self._detect_long_methods(tree, file_path))
        smells.extend(self._detect_deep_nesting(tree, file_path))
        smells.extend(self._detect_long_parameter_lists(tree, file_path))
        smells.extend(self._detect_magic_numbers(tree, file_path))
        smells.extend(self._detect_duplicate_code(content, file_path))

        return smells

    def _detect_long_methods(self, tree: ast.AST, file_path: str) -> List[Smell]:
        """检测过长函数"""
        smells = []
        threshold = self.get_config('long_method_threshold')

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                lines = node.end_lineno - node.lineno + 1 if node.end_lineno else 0

                if lines > threshold:
                    # 计算严重程度
                    if lines > threshold * 2:
                        severity = "high"
                    elif lines > threshold * 1.5:
                        severity = "medium"
                    else:
                        severity = "low"

                    smells.append(Smell(
                        file_path=file_path,
                        line_number=node.lineno,
                        smell_type="Long Method",
                        severity=severity,
                        message=f"函数 {node.name} 包含 {lines} 行，超过阈值 {threshold} 行",
                        suggestion="建议将函数拆分为多个更小的子函数，每个函数负责单一职责"
                    ))

        return smells

    def _detect_deep_nesting(self, tree: ast.AST, file_path: str) -> List[Smell]:
        """检测过深嵌套"""
        smells = []
        threshold = self.get_config('deep_nesting_threshold')

        def visit_node(node: ast.AST, current_depth: int = 0):
            """递归访问节点，跟踪嵌套深度"""
            # 增加嵌套深度的节点类型
            nesting_nodes = (ast.If, ast.For, ast.While, ast.Try,
                            ast.With, ast.Match, ast.While, ast.AsyncFor)

            if isinstance(node, nesting_nodes):
                current_depth += 1

                if current_depth > threshold:
                    # 计算严重程度
                    if current_depth > threshold * 2:
                        severity = "high"
                    elif current_depth > threshold * 1.5:
                        severity = "medium"
                    else:
                        severity = "low"

                    smells.append(Smell(
                        file_path=file_path,
                        line_number=node.lineno,
                        smell_type="Deep Nesting",
                        severity=severity,
                        message=f"嵌套层级 {current_depth} 超过阈值 {threshold}",
                        suggestion="建议重构代码减少嵌套，可以使用卫语句、提取函数等方法"
                    ))

            # 递归访问子节点
            for child in ast.iter_child_nodes(node):
                visit_node(child, current_depth)

        visit_node(tree)
        return smells

    def _detect_long_parameter_lists(self, tree: ast.AST, file_path: str) -> List[Smell]:
        """检测过长参数列表"""
        smells = []
        threshold = self.get_config('long_parameter_threshold')

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                param_count = len(node.args.args) + len(node.args.kwonlyargs)

                if param_count > threshold:
                    # 计算严重程度
                    if param_count > threshold * 2:
                        severity = "high"
                    elif param_count > threshold * 1.5:
                        severity = "medium"
                    else:
                        severity = "low"

                    smells.append(Smell(
                        file_path=file_path,
                        line_number=node.lineno,
                        smell_type="Long Parameter List",
                        severity=severity,
                        message=f"函数 {node.name} 有 {param_count} 个参数，超过阈值 {threshold}",
                        suggestion="建议使用参数对象模式，将相关参数封装到一个数据类或字典中"
                    ))

        return smells

    def _detect_magic_numbers(self, tree: ast.AST, file_path: str) -> List[Smell]:
        """检测神奇数字"""
        smells = []
        exclusions = self.get_config('magic_number_exclusions')

        # 查找上下文中可能是注释或文档字符串的部分
        def is_in_docstring_or_comment(node: ast.AST, line: int) -> bool:
            """检查给定行是否在文档字符串或注释中"""
            # 简化实现：检查是否在函数/类定义的文档字符串中
            if hasattr(node, 'body') and node.body:
                first_stmt = node.body[0]
                if isinstance(first_stmt, ast.Expr) and isinstance(first_stmt.value, ast.Constant):
                    if first_stmt.lineno <= line <= first_stmt.end_lineno:
                        return True
            return False

        for node in ast.walk(tree):
            # 检查数字常量
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                value = node.value

                # 排除常见值
                if value in exclusions:
                    continue

                # 检查是否在注释或文档字符串中
                if is_in_docstring_or_comment(node, node.lineno):
                    continue

                # 严重程度：根据值的特殊性判断
                if (isinstance(value, int) and (value > 1000 or value < -100) or
                    isinstance(value, float) and (value not in [0.5, 0.1, 0.01])):
                    severity = "medium"
                else:
                    severity = "low"

                smells.append(Smell(
                    file_path=file_path,
                    line_number=node.lineno,
                    smell_type="Magic Number",
                    severity=severity,
                    message=f"使用未命名的数字常量 {value}",
                    suggestion=f"建议定义常量（如: CONSTANT_NAME = {value}）并替换使用位置"
                ))

        return smells

    def _detect_duplicate_code(self, content: str, file_path: str) -> List[Smell]:
        """检测重复代码块"""
        smells = []
        min_lines = self.get_config('duplicate_lines_threshold')
        similarity_threshold = self.get_config('duplicate_similarity_threshold')

        lines = content.splitlines()
        line_count = len(lines)

        if line_count < min_lines * 2:
            return smells

        # 为每一行生成标准化的哈希值（忽略空格、注释）
        line_hashes = []
        for i, line in enumerate(lines):
            # 标准化：去除前后空格、注释，转换为小写
            normalized = re.sub(r'\s+', ' ', line.strip())  # 合并空白字符
            normalized = re.sub(r'#.*$', '', normalized)  # 移除注释
            normalized = normalized.strip().lower()
            line_hashes.append((i + 1, normalized))  # 行号从1开始

        # 查找相似的代码块
        processed_ranges = set()

        for i in range(line_count - min_lines + 1):
            if i in processed_ranges:
                continue

            current_block = line_hashes[i:i + min_lines]
            current_text = ' '.join([hash_val for _, hash_val in current_block])

            # 查找后续可能的重复块
            for j in range(i + min_lines, line_count - min_lines + 1):
                if j in processed_ranges:
                    continue

                compare_block = line_hashes[j:j + min_lines]
                compare_text = ' '.join([hash_val for _, hash_val in compare_block])

                # 计算相似度（简化版：基于共同单词）
                current_words = set(current_text.split())
                compare_words = set(compare_text.split())

                if not current_words:
                    break

                similarity = len(current_words.intersection(compare_words)) / len(current_words)

                if similarity >= similarity_threshold:
                    # 标记为已处理
                    for k in range(i, i + min_lines):
                        processed_ranges.add(k)
                    for k in range(j, j + min_lines):
                        processed_ranges.add(k)

                    severity = "medium" if similarity > 0.9 else "low"

                    smells.append(Smell(
                        file_path=file_path,
                        line_number=current_block[0][0],
                        smell_type="Duplicate Code",
                        severity=severity,
                        message=f"发现重复代码块（相似度 {similarity:.1%}），起始行: {current_block[0][0]} 和 {compare_block[0][0]}",
                        suggestion="建议将重复代码提取到公共函数或类中，提高代码复用性"
                    ))

        return smells


class JSDetector(BaseDetector):
    """JavaScript/TypeScript代码检测器（基于正则表达式和行统计）"""

    def detect(self, file_path: str, content: str) -> List[Smell]:
        """检测JS/TS文件中的代码坏味道"""
        smells = []

        # 检测各种坏味道（使用简化的文本分析方法）
        smells.extend(self._detect_long_functions(content, file_path))
        smells.extend(self._detect_deep_nesting(content, file_path))
        smells.extend(self._detect_long_parameter_lists(content, file_path))
        smells.extend(self._detect_magic_numbers(content, file_path))
        smells.extend(self._detect_duplicate_code(content, file_path))

        return smells

    def _detect_long_functions(self, content: str, file_path: str) -> List[Smell]:
        """检测过长函数（简化实现）"""
        smells = []
        threshold = self.get_config('long_method_threshold')

        lines = content.splitlines()
        line_count = len(lines)

        # 查找函数定义
        function_patterns = [
            r'\bfunction\s+\w+\s*\(',  # 函数声明
            r'\bconst\s+\w+\s*=\s*function\s*\(',  # 函数表达式
            r'\blet\s+\w+\s*=\s*function\s*\(',  # 函数表达式
            r'\bconst\s+\w+\s*=\s*\(.*?\)\s*=>',  # 箭头函数
            r'\blet\s+\w+\s*=\s*\(.*?\)\s*=>',  # 箭头函数
        ]

        function_starts = []
        for i, line in enumerate(lines):
            for pattern in function_patterns:
                if re.search(pattern, line):
                    function_starts.append(i + 1)  # 行号从1开始
                    break

        # 简单估算函数长度（实际实现需要跟踪花括号）
        for start_line in function_starts:
            # 向前查找可能的函数结束
            end_line = start_line + threshold + 10  # 给予一定缓冲
            if end_line > line_count:
                end_line = line_count

            # 统计函数体行数（简化）
            function_lines = end_line - start_line + 1

            if function_lines > threshold:
                if function_lines > threshold * 2:
                    severity = "high"
                elif function_lines > threshold * 1.5:
                    severity = "medium"
                else:
                    severity = "low"

                smells.append(Smell(
                    file_path=file_path,
                    line_number=start_line,
                    smell_type="Long Method",
                    severity=severity,
                    message=f"函数可能包含 {function_lines} 行，超过阈值 {threshold} 行",
                    suggestion="建议将函数拆分为多个更小的子函数，每个函数负责单一职责"
                ))

        return smells

    def _detect_deep_nesting(self, content: str, file_path: str) -> List[Smell]:
        """检测过深嵌套（简化实现）"""
        smells = []
        threshold = self.get_config('deep_nesting_threshold')

        lines = content.splitlines()
        current_depth = 0

        for i, line in enumerate(lines):
            # 统计缩进变化（假设使用2或4个空格）
            leading_spaces = len(line) - len(line.lstrip(' '))

            # 简单估算嵌套深度
            depth = leading_spaces // 4  # 假设4空格缩进

            if depth > current_depth and depth > threshold:
                severity = "high" if depth > threshold * 2 else "medium"
                smells.append(Smell(
                    file_path=file_path,
                    line_number=i + 1,
                    smell_type="Deep Nesting",
                    severity=severity,
                    message=f"嵌套层级可能达到 {depth}，超过阈值 {threshold}",
                    suggestion="建议重构代码减少嵌套，可以使用卫语句、提取函数等方法"
                ))

            current_depth = depth

        return smells

    def _detect_long_parameter_lists(self, content: str, file_path: str) -> List[Smell]:
        """检测过长参数列表（简化实现）"""
        smells = []
        threshold = self.get_config('long_parameter_threshold')

        # 查找函数参数
        patterns = [
            r'\bfunction\s+\w+\s*\((.*?)\)',
            r'\bconst\s+\w+\s*=\s*function\s*\((.*?)\)',
            r'\bconst\s+\w+\s*=\s*\((.*?)\)\s*=>',
        ]

        lines = content.splitlines()
        for i, line in enumerate(lines):
            for pattern in patterns:
                match = re.search(pattern, line)
                if match:
                    params_str = match.group(1)
                    # 简单分割参数（不处理复杂情况）
                    params = [p.strip() for p in params_str.split(',') if p.strip()]
                    param_count = len(params)

                    if param_count > threshold:
                        severity = "high" if param_count > threshold * 2 else "medium"
                        smells.append(Smell(
                            file_path=file_path,
                            line_number=i + 1,
                            smell_type="Long Parameter List",
                            severity=severity,
                            message=f"函数可能有 {param_count} 个参数，超过阈值 {threshold}",
                            suggestion="建议使用参数对象模式，将相关参数封装到一个对象中"
                        ))

        return smells

    def _detect_magic_numbers(self, content: str, file_path: str) -> List[Smell]:
        """检测神奇数字（简化实现）"""
        smells = []
        exclusions = self.get_config('magic_number_exclusions')

        lines = content.splitlines()
        for i, line in enumerate(lines):
            # 查找数字，但排除注释和字符串中的数字
            line_no_comments = re.sub(r'//.*$', '', line)
            line_no_strings = re.sub(r'[\'"].*?[\'"]', '', line_no_comments)

            # 查找数字
            numbers = re.findall(r'-?\d+(\.\d+)?', line_no_strings)

            for num_str in numbers:
                try:
                    if '.' in num_str:
                        value = float(num_str)
                    else:
                        value = int(num_str)

                    if value not in exclusions:
                        severity = "medium" if abs(value) > 100 else "low"
                        smells.append(Smell(
                            file_path=file_path,
                            line_number=i + 1,
                            smell_type="Magic Number",
                            severity=severity,
                            message=f"使用未命名的数字常量 {value}",
                            suggestion=f"建议定义常量（如: const CONSTANT_NAME = {value}）并替换使用位置"
                        ))
                except:
                    pass

        return smells

    def _detect_duplicate_code(self, content: str, file_path: str) -> List[Smell]:
        """检测重复代码块（复用Python检测器的实现）"""
        python_detector = PythonDetector(self.config)
        return python_detector._detect_duplicate_code(content, file_path)


class DetectorFactory:
    """检测器工厂类，根据文件扩展名创建相应的检测器"""

    @staticmethod
    def create_detector(file_ext: str, config: Optional[Dict] = None) -> BaseDetector:
        """创建检测器"""
        if file_ext == '.py':
            return PythonDetector(config)
        elif file_ext in ('.js', '.ts'):
            return JSDetector(config)
        else:
            raise ValueError(f"不支持的文件类型: {file_ext}")


# 全局检测器映射
_EXTENSION_MAPPING = {
    '.py': PythonDetector,
    '.js': JSDetector,
    '.ts': JSDetector,
}
