#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件: 混合坏味道 (Mixed Smells)
这个文件包含多种类型的代码坏味道，用于测试检测器的综合能力
"""


def complex_function_with_multiple_smells(
    param1, param2, param3, param4, param5, param6
):
    """
    这个函数包含多种坏味道:
    1. Long Parameter List: 6个参数（超过阈值5个）
    2. Long Method: 超过50行
    3. Deep Nesting: 超过4层嵌套
    4. Magic Number: 使用多个未命名数字常量
    """
    result = 0

    # 第1层嵌套
    if param1 > 0:
        # 第2层嵌套
        for i in range(param2):
            # 第3层嵌套
            while i < param3:
                # 第4层嵌套
                try:
                    # 第5层嵌套 - 超过阈值
                    if i % 2 == 0:
                        # Magic Number: 42, 100, 0.5
                        result += param4 * 42 + 100
                        temp = result * 0.5
                    else:
                        # Magic Number: 3.14, 2.718
                        result += param5 * 3.14 - 2.718
                        temp = result / 2

                    # 更多的嵌套
                    if temp > 1000:
                        # 第6层嵌套
                        for j in range(5):
                            result += j * param6
                except Exception as e:
                    print(f"Error: {e}")
                finally:
                    i += 1

    # 继续添加代码使函数变得更长
    for k in range(10):
        result += k * k

    # Magic Number: 999, 500
    if result > 999:
        result = 500

    # 更多的代码
    items = []
    for m in range(20):
        items.append(m * 2 + 1)

    # Deep Nesting 再次出现
    for item in items:
        if item % 2 == 0:
            if item > 10:
                if item < 20:
                    result += item

    return result


def duplicate_code_section_1(data):
    """重复代码段 1"""
    processed = []

    for item in data:
        if not item:
            continue

        # 提取信息
        info = {
            'id': item.get('id', ''),
            'name': item.get('name', ''),
            'value': item.get('value', 0)
        }

        # 验证数据
        if info['value'] < 0:
            info['value'] = 0

        if len(info['name']) > 50:
            info['name'] = info['name'][:50] + '...'

        processed.append(info)

    return processed


def duplicate_code_section_2(data):
    """重复代码段 2 - 与重复代码段 1 高度相似"""
    result = []

    for item in data:
        if not item:
            continue

        # 提取信息 - 与重复代码段 1 几乎相同
        info = {
            'id': item.get('id', ''),
            'name': item.get('name', ''),
            'value': item.get('value', 0)
        }

        # 验证数据 - 与重复代码段 1 几乎相同
        if info['value'] < 0:
            info['value'] = 0

        if len(info['name']) > 50:
            info['name'] = info['name'][:50] + '...'

        # 只有这里是不同的
        info['processed_at'] = '2024-01-01'

        result.append(info)

    return result


# 全局范围的 Magic Number
DEFAULT_TIMEOUT = 30  # 这是一个常量，不是 Magic Number
MAX_RETRIES = 5       # 这是一个常量，不是 Magic Number

# Magic Number: 1000, 0.05, 24
THRESHOLD = 1000
INTEREST_RATE = 0.05
HOURS_IN_DAY = 24


def function_with_many_magic_numbers(a, b, c):
    """包含多个 Magic Number 的函数"""
    # Magic Number: 7, 30, 365
    result = a * 7 + b * 30 + c * 365

    # Magic Number: 12, 100
    monthly_result = result / 12 * 100

    # Magic Number: 0.15, 200
    if monthly_result > 200:
        monthly_result *= 0.15

    return monthly_result
